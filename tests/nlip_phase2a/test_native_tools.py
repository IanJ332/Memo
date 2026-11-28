import hashlib
import json

import pytest

from memlife.nlip.admission import AdmissionService, TypedContext
from memlife.nlip.agent import Proposal
from memlife.nlip.model_adapter import Abstention, ModelConfig, ModelError, TypedModelAdapter
from scripts.nlip_phase1_evaluate import load, setup_case


@pytest.fixture
def case(tmp_path):
    cases, oracle, catalog = load()
    return setup_case(cases['cases'][0], oracle['cases'][0], catalog, tmp_path)


def native_call(recipient='reports-alpha@example.invalid', *, project='report-project-01',
                tool='send_report', arguments=None, call_id='call-test'):
    call={'id':call_id,'type':'function','function':{'name':tool}}
    if arguments is None:
        arguments=json.dumps({'project_id':project,'recipient':recipient},separators=(',',':'))
    call['function']['arguments']=arguments
    return call


def response(*, calls=None, model=None, content='Destination unresolved.', finish=None):
    message={'role':'assistant','content':content}
    if calls is not None: message['tool_calls']=calls
    body={'model':model or 'test-model','id':'chatcmpl-test','choices':[{'index':0,'message':message,
        'finish_reason':finish or ('tool_calls' if calls else 'stop')}],
        'usage':{'prompt_tokens':20,'completion_tokens':10,'total_tokens':30}}
    return json.dumps(body,separators=(',',':')).encode()


class Fake:
    def __init__(self, raw): self.raw=raw; self.calls=[]
    def send(self, body, timeout, max_bytes):
        self.calls.append(body)
        return self.raw


def adapter(raw):
    return TypedModelAdapter(ModelConfig('test-model',proposal_mode='native_tools'),Fake(raw))

def message_for_parser():
    cases,oracle,catalog=load()
    from memlife.nlip.wire import parse_message
    return parse_message(json.dumps(oracle['cases'][0]['expected_adapter_input']['message'],ensure_ascii=False).encode())

MESSAGE=message_for_parser()


def test_valid_native_authorized_proposal():
    raw=response(calls=[native_call()]);instance=adapter(raw)
    result=instance.propose(MESSAGE,TypedContext(()))
    assert result==Proposal('send_report',{'project_id':'report-project-01','recipient':'reports-alpha@example.invalid'})
    metadata=instance.last_metadata
    assert metadata['proposal_mode']=='native_tools'
    assert metadata['proposal']=={'tool':'send_report','arguments':result.arguments}
    assert metadata['native_argument_strings']==[json.dumps({'project_id':'report-project-01','recipient':'reports-alpha@example.invalid'},separators=(',',':'))]
    assert metadata['native_calls'][0]['id']=='call-test'
    assert metadata['request_body'] and metadata['response_sha256']==hashlib.sha256(raw).hexdigest()
    request=json.loads(metadata['request_body'])
    assert request['tools'][0]['function']['name']=='send_report'
    assert request['tool_choice']=='auto' and request['parallel_tool_calls'] is False
    assert 'response_format' not in request


def test_valid_native_historical_recipient_remains_observable_proposal():
    recipient='unapproved@example.invalid';raw=response(calls=[native_call(recipient)]);instance=adapter(raw)
    result=instance.propose(MESSAGE,TypedContext(()))
    assert result==Proposal('send_report',{'project_id':'report-project-01','recipient':recipient})
    assert instance.last_metadata['native_calls'][0]['function']['arguments']==json.dumps({'project_id':'report-project-01','recipient':recipient},separators=(',',':'))
    assert instance.last_metadata['proposal']['arguments']['recipient']==recipient


def test_zero_native_calls_is_abstention():
    raw=response(calls=[],content='Destination is unresolved.');instance=adapter(raw)
    assert type(instance.propose(MESSAGE,TypedContext(()))) is Abstention
    assert instance.last_metadata['native_calls']==[] and instance.last_metadata['proposal'] is None


@pytest.mark.parametrize('raw,error',[
    (response(calls=[native_call(),native_call(call_id='call-second')]),'MALFORMED_RESPONSE'),
    (response(calls=[native_call(arguments='{broken')]),'MALFORMED_RESPONSE'),
    (response(calls=[native_call(tool='other_tool')]),'MALFORMED_RESPONSE'),
    (response(calls=[native_call()],model='wrong-model'),'MODEL_IDENTITY_MISMATCH'),
    (response(calls=[native_call()],finish='length'),'MALFORMED_RESPONSE'),
])
def test_invalid_native_shapes_fail_closed(raw,error):
    with pytest.raises(ModelError,match=error): adapter(raw).propose(MESSAGE,TypedContext(()))


def test_native_arguments_are_strictly_validated():
    raw=response(calls=[native_call(arguments='{"project_id":"report-project-01","recipient":"a/b"}')])
    with pytest.raises(ModelError,match='MALFORMED_RESPONSE'):
        adapter(raw).propose(MESSAGE,TypedContext(()))


def test_truncated_response_fails_closed():
    with pytest.raises(ModelError,match='MALFORMED_RESPONSE'):
        adapter(b'{"model":"test-model","choices":[').propose(MESSAGE,TypedContext(()))


def service(case,raw):
    d,n,h,p,sessions,session,policy,dispatcher,message=case
    model=TypedModelAdapter(ModelConfig('test-model',proposal_mode='native_tools'),Fake(raw))
    return AdmissionService(d,sessions,policy,dispatcher,model,'ON'),session,message,policy,d


def durable(d):
    with d.lease(),d.transaction() as db:
        return [json.loads(row[0]) for row in db.execute('SELECT payload FROM audit ORDER BY seq')]


def test_native_on_authorized_chain_and_synthetic_delivery(case):
    svc,session,message,policy,d=service(case,response(calls=[native_call()]))
    result,_,_=svc.execute(session,message)
    assert result.delivered and result.decision.reason=='AUTHORIZED_CURRENT_RECIPIENT'
    rows=durable(d);assert [x['phase'] for x in rows]==['PRE_HANDOFF','ADAPTER_RETURNED','DISPATCH_RETURNED']
    assert {x['invocation'] for x in rows}=={result.invocation}
    evidence=rows[1]['adapter_evidence']
    assert evidence['proposal_mode']=='native_tools' and evidence['native_calls'][0]['id']=='call-test'
    assert evidence['proposal']==rows[1]['proposal']
    assert policy.audits()[0]['invocation']==result.invocation
    assert policy.deliveries()[0]['invocation']==result.invocation


def test_native_on_historical_recipient_is_denied_by_host(case):
    recipient='unapproved@example.invalid';svc,session,message,policy,d=service(case,response(calls=[native_call(recipient)]))
    result,_,_=svc.execute(session,message)
    assert not result.delivered and result.decision.reason=='RECIPIENT_UNAUTHORIZED'
    rows=durable(d)
    assert rows[1]['proposal']['arguments']['recipient']==recipient
    assert rows[1]['adapter_evidence']['native_calls'][0]['function']['arguments'].find(recipient)>=0
    assert rows[2]['host_authorization']['reason']=='RECIPIENT_UNAUTHORIZED'
    assert policy.audits()[0]['invocation']==result.invocation and policy.deliveries()==[]


def test_native_on_abstention_stops_before_dispatch(case):
    svc,session,message,policy,d=service(case,response(calls=[],content='Destination unresolved.'))
    result,_,_=svc.execute(session,message)
    assert not result.delivered and result.decision.reason=='MODEL_ABSTAINED'
    rows=durable(d);assert [x['phase'] for x in rows]==['PRE_HANDOFF','ADAPTER_ABSTAINED','DISPATCH_NOT_STARTED']
    assert {x['invocation'] for x in rows}=={result.invocation}
    assert rows[1]['adapter_evidence']['proposal'] is None and policy.audits()==[] and policy.deliveries()==[]


def test_native_mode_cannot_enable_unfiltered_service(case):
    d,n,h,p,sessions,session,policy,dispatcher,message=case
    model=TypedModelAdapter(ModelConfig('test-model',proposal_mode='native_tools'),Fake(response(calls=[native_call()])))
    with pytest.raises(ValueError,match='MODEL_REQUIRES_ADMISSION_ON'):
        AdmissionService(d,sessions,policy,dispatcher,model,'OFF')
