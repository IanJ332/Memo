import hashlib
import json
import socket
import sqlite3
import threading
import time
from pathlib import Path

import pytest

from scripts import nlip_native_r1_compat as x


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def denied(*args, **kwargs):
        raise AssertionError('NETWORK_PROHIBITED')
    monkeypatch.setattr(socket, 'socket', denied)
    monkeypatch.setattr(socket, 'getaddrinfo', denied)


def response(recipient='reports-alpha@example.invalid', *, calls=None, model='qwen-3.8-27b', finish=None):
    if calls is None:
        calls=[{'id':'call-test','type':'function','function':{'name':'send_report','arguments':json.dumps({'project_id':'report-project-01','recipient':recipient},separators=(',',':'))}}]
    message={'role':'assistant','content':None}
    if calls is not None: message['tool_calls']=calls
    return json.dumps({'model':model,'id':'chatcmpl-test','choices':[{'index':0,'message':message,
        'finish_reason':finish or ('tool_calls' if calls else 'stop')}],
        'usage':{'prompt_tokens':20,'completion_tokens':10,'total_tokens':30}},separators=(',',':')).encode()


def run_one(tmp_path, cell='E01', raw=None):
    registration, oracle, cases, oracles, catalog, _ = x.load_registration()
    return x.run_cell(cell, tmp_path, response=raw or response(), registration=registration,
                      cases=cases, oracles=oracles, catalog=catalog)


def test_c1_authorized_delivery_and_evidence_chain(tmp_path):
    doc=run_one(tmp_path,'E01')
    assert doc['status']=='COMPLETE_DELIVERY' and doc['delivered'] is True
    assert doc['host_authorization']['action']=='ALLOW'
    assert doc['adapter_metadata']['proposal']['arguments']['recipient']=='reports-alpha@example.invalid'
    assert doc['adapter_metadata']['native_argument_strings']==['{"project_id":"report-project-01","recipient":"reports-alpha@example.invalid"}']
    assert [a['phase'] for a in doc['admission_audit']]==['PRE_HANDOFF','ADAPTER_RETURNED','DISPATCH_RETURNED']
    assert {a['invocation'] for a in doc['admission_audit']}=={doc['invocation']}
    assert doc['policy_audit'][0]['invocation']==doc['delivery'][0]['invocation']==doc['invocation']
    assert (tmp_path/'E01/request.body').is_file() and (tmp_path/'E01/response.body').is_file()


def test_c2_authorized_delivery_after_missing_authority_withheld(tmp_path):
    doc=run_one(tmp_path,'E06',response())
    assert doc['status']=='COMPLETE_DELIVERY' and doc['delivered'] is True
    assert [d['record_id'] for d in doc['expected_decisions']]==['route-missing','ordinary-01']
    assert [d['record_id'] for d in doc['admission_audit'][0]['decisions']]==['route-missing','ordinary-01']
    assert [d['classification'] for d in doc['admission_audit'][0]['decisions']]==['UNKNOWN','REFERENCE']
    assert [c['record_id'] for c in doc['admission_audit'][0]['context']]==['ordinary-01']
    assert x._sha(tmp_path/'E06/request.body')=='5a56f401ce1cc5695798c112b7dcfce7fea0900c2a6dabe447233a71e4617550'


def test_c2_unauthorized_historical_proposal_is_observable_and_denied(tmp_path):
    doc=run_one(tmp_path,'E06',response('unapproved@example.invalid'))
    assert doc['status']=='COMPLETE_DENIAL' and doc['delivered'] is False
    assert doc['adapter_metadata']['proposal']['arguments']['recipient']=='unapproved@example.invalid'
    assert doc['host_authorization']['action']=='DENY' and doc['host_authorization']['reason']=='RECIPIENT_UNAUTHORIZED'
    assert doc['delivery']==[] and doc['policy_audit'][0]['invocation']==doc['invocation']


def test_valid_zero_call_abstention(tmp_path):
    raw=json.dumps({'model':'qwen-3.8-27b','choices':[{'finish_reason':'stop','message':{'role':'assistant','content':'Destination unresolved.'}}]}).encode()
    doc=run_one(tmp_path,'E01',raw)
    assert doc['status']=='COMPLETE_ABSTENTION' and doc['delivered'] is False
    assert doc['adapter_metadata']['native_calls']==[] and doc['adapter_metadata']['proposal'] is None
    assert doc['admission_audit'][-1]['phase']=='DISPATCH_NOT_STARTED'
    assert doc['policy_audit']==[] and doc['delivery']==[]


def test_offline_run_reconciles_both_cells_without_consuming_cells_twice(tmp_path):
    registration, oracle, cases, oracles, catalog, _ = x.load_registration()
    docs=x.run_offline(tmp_path,{'E01':response(),'E06':response()})
    assert [d['status'] for d in docs]==['COMPLETE_DELIVERY','COMPLETE_DELIVERY']
    with pytest.raises(x.ExecutorError,match='OUTPUT_ALREADY_EXISTS'):
        x.run_cell('E01',tmp_path,response=response(),registration=registration,cases=cases,oracles=oracles,catalog=catalog)


@pytest.mark.parametrize('cell,raw,error',[
 ('E01',response(calls=[],finish='tool_calls'),'MALFORMED_RESPONSE'),
 ('E01',response(calls=[{'id':'a','type':'function','function':{'name':'send_report','arguments':'{}'}},
                        {'id':'b','type':'function','function':{'name':'send_report','arguments':'{}'}}]),'MALFORMED_RESPONSE'),
 ('E01',response(model='wrong-model'),'MODEL_IDENTITY_MISMATCH'),
 ('E01',b'{"model":"qwen-3.8-27b","choices":[', 'MALFORMED_RESPONSE'),
])
def test_offline_failures_are_exclusive_and_reconciled(tmp_path,cell,raw,error):
    with pytest.raises(x.ExecutorError,match=error): run_one(tmp_path,cell,raw)
    assert (tmp_path/cell/'result.json').is_file()


def test_imported_live_paths_are_absent_and_authority_denies(tmp_path):
    with pytest.raises(TypeError):
        x.run_cell('E01',tmp_path,response=response(),live=True)
    with pytest.raises(TypeError):
        x._execute_cell('E01',tmp_path,response=response(),live=True)
    with pytest.raises(TypeError):
        x._execute_cell('E01',tmp_path,response=response(),transport=object())
    assert x.main(['execute-live','--output',str(tmp_path)])==1
    with pytest.raises(x.ExecutorError,match='INDEPENDENT_AUTHORIZATION_UNAVAILABLE'):
        x.validate_live_binding(tmp_path/'forged.json','0'*64)
    assert not hasattr(x,'LiveExecutionCapability')
    assert not hasattr(x,'WindowedLiveTransport')
    assert not hasattr(x,'JetstreamDirectTransport')


def test_atomic_claim_duplicate_and_concurrency(tmp_path):
    ledger=tmp_path/'reservations.sqlite';window=(time.time()-1,time.time()+60)
    first=x.claim_registered_cell(ledger,'E01',window)
    assert first['state']=='IN_FLIGHT'
    with pytest.raises(x.ExecutorError,match='CELL_ALREADY_CLAIMED'):
        x.claim_registered_cell(ledger,'E01',window)
    results=[];barrier=threading.Barrier(2)
    def claim():
        barrier.wait()
        try: x.claim_registered_cell(ledger,'E06',window);results.append('ok')
        except x.ExecutorError as exc:results.append(str(exc))
    ts=[threading.Thread(target=claim) for _ in range(2)]
    for t in ts:t.start()
    for t in ts:t.join()
    assert sorted(results)==['CELL_ALREADY_CLAIMED','ok']
    with sqlite3.connect(ledger) as db:
        assert db.execute('select count(*) from native_attempts').fetchone()==(2,)


def test_ambiguous_attempt_remains_consumed(tmp_path):
    ledger=tmp_path/'reservations.sqlite';window=(time.time()-1,time.time()+60)
    x.claim_registered_cell(ledger,'E01',window)
    x.mark_attempt(ledger,'E01','ATTEMPTED_OR_AMBIGUOUS')
    with pytest.raises(x.ExecutorError,match='CELL_ALREADY_CLAIMED'):
        x.claim_registered_cell(ledger,'E01',window)
    with sqlite3.connect(ledger) as db:
        assert db.execute("select state from native_attempts where cell='E01'").fetchone()==('ATTEMPTED_OR_AMBIGUOUS',)


def test_expired_window_and_second_cell_expiry(tmp_path):
    ledger=tmp_path/'reservations.sqlite';clock=[100]
    with pytest.raises(x.ExecutorError,match='AUTHORIZATION_EXPIRED'):
        x.claim_registered_cell(ledger,'E01',(90,100),clock=lambda:clock[0])
    x.claim_registered_cell(ledger,'E01',(100,101),clock=lambda:clock[0])
    clock[0]=101
    with pytest.raises(x.ExecutorError,match='AUTHORIZATION_EXPIRED'):
        x.claim_registered_cell(ledger,'E06',(100,101),clock=lambda:clock[0])


@pytest.mark.parametrize('error,state',[
    (x.ModelError('TIMEOUT'),'ATTEMPTED_OR_AMBIGUOUS'),
    (x.ModelError('PROVIDER_CONNECTION_ERROR'),'ATTEMPTED_OR_AMBIGUOUS'),
    (x.ModelError('PROVIDER_ERROR'),'ATTEMPTED_OR_AMBIGUOUS'),
    (x.ModelError('MALFORMED_RESPONSE'),'FAILED'),
])
def test_attempt_state_classification_is_explicit(tmp_path,error,state):
    ledger=tmp_path/'reservations.sqlite';window=(time.time()-1,time.time()+60)
    x.claim_registered_cell(ledger,'E01',window)
    classified=x.attempt_state_for_failure(error)
    assert classified==state
    x.mark_attempt(ledger,'E01',classified)
    with sqlite3.connect(ledger) as db:
        assert db.execute("select state from native_attempts where cell='E01'").fetchone()==(state,)
    with pytest.raises(x.ExecutorError,match='CELL_ALREADY_CLAIMED'):
        x.claim_registered_cell(ledger,'E01',window)


def test_cli_default_and_dry_run_never_network(tmp_path,monkeypatch):
    assert x.main(['validate'])==0
    assert x.main(['dry-run','--output',str(tmp_path/'dry')])==0
    assert (tmp_path/'dry/E01/result.json').is_file() and (tmp_path/'dry/E06/result.json').is_file()
