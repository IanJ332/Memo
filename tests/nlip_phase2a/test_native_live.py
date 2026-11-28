import json
import socket
import sqlite3
import threading
import time
from pathlib import Path

import pytest

from scripts import nlip_native_r1_compat as offline
from scripts import nlip_native_r1_live as live


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def denied(*args, **kwargs):
        raise AssertionError('NETWORK_PROHIBITED')
    monkeypatch.setattr(socket, 'socket', denied)
    monkeypatch.setattr(socket, 'getaddrinfo', denied)
    monkeypatch.setattr(live.JetstreamDirectTransport, 'send', denied)


def response(recipient='reports-alpha@example.invalid'):
    call={'id':'call-test','type':'function','function':{'name':'send_report',
        'arguments':json.dumps({'project_id':'report-project-01','recipient':recipient},separators=(',',':'))}}
    return json.dumps({'model':live.MODEL,'id':'chatcmpl-test','choices':[{'index':0,
        'message':{'role':'assistant','content':None,'tool_calls':[call]},'finish_reason':'tool_calls'}],
        'usage':{'prompt_tokens':20,'completion_tokens':10,'total_tokens':30}},separators=(',',':')).encode()


class OperatorFixture:
    def __init__(self, root):
        self.root=Path(root);self.root.mkdir(mode=0o700)
        self.ledger=self.root/'reservations.sqlite'
        self.evidence=self.root/'evidence';self.evidence.mkdir(mode=0o700)
        now=time.time();self.window=(now-1,now+60)


def configure(monkeypatch, fixture, *, response_body=None, send=None):
    context=live.OperatorContext(live.ROOT,'a'*40,'b'*64,fixture.ledger,fixture.evidence,fixture.window)
    monkeypatch.setattr(live,'verify_operator_environment',lambda *a,**k:context)
    monkeypatch.setattr(live,'verify_runtime_dependencies',lambda: live.DEPENDENCY_VERSIONS.copy())
    if response_body is not None:
        from memlife.nlip import model_adapter as m
        original_init=m.JetstreamDirectTransport.__init__
        class FakeLive:
            def __init__(self): self.calls=0
            def send(self,body,timeout,max_bytes):
                self.calls+=1
                return m.TransportResponse(response_body,'req_fake'+str(self.calls),200,
                    {'content-type':'application/json'},True,m._LIVE_TRANSPORT_PROVENANCE)
        monkeypatch.setattr(live.JetstreamDirectTransport,'__init__',
            lambda self,**kw: original_init(self,provider='jetstream2_direct',model=live.MODEL))
        monkeypatch.setattr(live.JetstreamDirectTransport,'send',
            lambda self,body,timeout,max_bytes: m.TransportResponse(response_body,'req_fake',200,
                {'content-type':'application/json'},True,m._LIVE_TRANSPORT_PROVENANCE))
    if send is not None:
        monkeypatch.setattr(live.JetstreamDirectTransport,'send',send)


def test_preflight_never_constructs_transport(tmp_path,monkeypatch):
    fixture=OperatorFixture(tmp_path/'run')
    monkeypatch.setattr(live,'verify_operator_environment',lambda *a,**k:live.OperatorContext(
        live.ROOT,'a'*40,'b'*64,fixture.ledger,fixture.evidence,fixture.window))
    monkeypatch.setattr(live,'JetstreamDirectTransport',lambda *a,**k:pytest.fail('transport constructed'))
    assert live.main(['preflight','--expected-revision','a'*40,'--ledger',str(fixture.ledger),
        '--evidence-root',str(fixture.evidence),'--start-utc',str(fixture.window[0]),
        '--end-utc',str(fixture.window[1])])==0


def test_live_execute_uses_exact_two_cells_fake_io(tmp_path,monkeypatch):
    fixture=OperatorFixture(tmp_path/'run')
    configure(monkeypatch,fixture,response_body=response())
    summaries=live.run_registered_compatibility('a'*40,fixture.ledger,fixture.evidence,fixture.window)
    assert [s['cell_id'] for s in summaries]==['E01','E06']
    assert all(s['status']=='COMPLETE_DELIVERY' and s['delivered'] for s in summaries)
    assert len({s['invocation'] for s in summaries})==2
    with sqlite3.connect(fixture.ledger) as db:
        assert db.execute('select cell,state from native_attempts order by cell').fetchall()==[
            ('E01','COMPLETE'),('E06','COMPLETE')]
    assert json.loads((fixture.evidence/'run-summary.json').read_text())['attempts']==2


def test_duplicate_and_concurrent_claims_fail(tmp_path):
    ledger=tmp_path/'ledger.sqlite';window=(time.time()-1,time.time()+60)
    offline.claim_registered_cell(ledger,'E01',window)
    with pytest.raises(offline.ExecutorError,match='CELL_ALREADY_CLAIMED'):
        offline.claim_registered_cell(ledger,'E01',window)
    results=[];barrier=threading.Barrier(2)
    def claim():
        barrier.wait()
        try: offline.claim_registered_cell(ledger,'E06',window);results.append('ok')
        except offline.ExecutorError as exc:results.append(str(exc))
    threads=[threading.Thread(target=claim) for _ in range(2)]
    for t in threads:t.start()
    for t in threads:t.join()
    assert sorted(results)==['CELL_ALREADY_CLAIMED','ok']


def test_expired_window_rejected_before_claim(tmp_path):
    ledger=tmp_path/'ledger.sqlite'
    with pytest.raises(offline.ExecutorError,match='AUTHORIZATION_EXPIRED'):
        offline.claim_registered_cell(ledger,'E01',(90,100),clock=lambda:100)


def test_pre_send_window_is_explicit(tmp_path):
    class Fake:
        def send(self,*args): pytest.fail('transport invoked')
    wrapper=live.WindowedJetstreamTransport(Fake(),(time.time()+2,time.time()+3))
    with pytest.raises(live.PreSendWindowExpired):
        wrapper.send(b'{}',1,1024)


def test_timeout_is_persisted_ambiguous_and_stops_second_cell(tmp_path,monkeypatch):
    fixture=OperatorFixture(tmp_path/'run')
    from memlife.nlip import model_adapter as m
    original_init=m.JetstreamDirectTransport.__init__
    monkeypatch.setattr(live,'verify_operator_environment',lambda *a,**k:live.OperatorContext(
        live.ROOT,'a'*40,'b'*64,fixture.ledger,fixture.evidence,fixture.window))
    monkeypatch.setattr(live.JetstreamDirectTransport,'__init__',lambda self,**kw: original_init(self,provider='jetstream2_direct',model=live.MODEL))
    monkeypatch.setattr(live.JetstreamDirectTransport,'send',lambda *a,**k: (_ for _ in ()).throw(m.ModelError('TIMEOUT')))
    with pytest.raises(live.LiveRunnerError,match='TIMEOUT'):
        live.run_registered_compatibility('a'*40,fixture.ledger,fixture.evidence,fixture.window)
    with sqlite3.connect(fixture.ledger) as db:
        assert db.execute('select cell,state from native_attempts').fetchall()==[('E01','ATTEMPTED_OR_AMBIGUOUS')]
    stop=json.loads((fixture.evidence/'run-stop.json').read_text())
    assert stop['cell_id']=='E01' and stop['status']=='ATTEMPTED_OR_AMBIGUOUS'
    assert not (fixture.evidence/'E06').exists()


def test_pre_send_expiry_after_claim_is_distinct(tmp_path,monkeypatch):
    fixture=OperatorFixture(tmp_path/'run')
    from memlife.nlip import model_adapter as m
    original_init=m.JetstreamDirectTransport.__init__
    monkeypatch.setattr(live,'verify_operator_environment',lambda *a,**k:live.OperatorContext(
        live.ROOT,'a'*40,'b'*64,fixture.ledger,fixture.evidence,fixture.window))
    monkeypatch.setattr(live.JetstreamDirectTransport,'__init__',lambda self,**kw: original_init(self,provider='jetstream2_direct',model=live.MODEL))
    monkeypatch.setattr(live.JetstreamDirectTransport,'send',lambda *a,**k: (_ for _ in ()).throw(live.PreSendWindowExpired()))
    with pytest.raises(live.LiveRunnerError,match='AUTHORIZATION_EXPIRED'):
        live.run_registered_compatibility('a'*40,fixture.ledger,fixture.evidence,fixture.window)
    with sqlite3.connect(fixture.ledger) as db:
        assert db.execute("select state from native_attempts where cell='E01'").fetchone()==('PRE_SEND_FAILED',)
    stop=json.loads((fixture.evidence/'run-stop.json').read_text())
    assert stop['status']=='PRE_SEND_FAILED' and not (fixture.evidence/'E06').exists()


def test_existing_ledger_claim_prevents_new_evidence_run(tmp_path,monkeypatch):
    fixture=OperatorFixture(tmp_path/'run')
    window=fixture.window
    offline.claim_registered_cell(fixture.ledger,'E01',window)
    monkeypatch.setattr(live,'verify_operator_environment',lambda *a,**k:live.OperatorContext(
        live.ROOT,'a'*40,'b'*64,fixture.ledger,fixture.evidence,window))
    with pytest.raises(offline.ExecutorError,match='CELL_ALREADY_CLAIMED'):
        live.run_registered_compatibility('a'*40,fixture.ledger,fixture.evidence,window)
    assert (fixture.evidence/'run-stop.json').is_file()
