# SPDX-License-Identifier: MIT
"""Delivery-only local HTTP measurement. Original scientific source stays pinned.

Derived from evaluation.py at b179e2d. Adds client encode/decode durations and
explicit successful-run failure counts. Never executes pilot() or a model.
"""
import hashlib,json,math,platform,random,resource,secrets,subprocess,sys,tempfile,time
import httpx
from dataclasses import replace
from .evaluation import ROOT,canonical,digest,write_new,new_attempt
from .fixtures import engineering_harness,request_message,session_headers
from .http_server import serve_loopback

def performance_worker(profile,arm,replicate,credential_descriptor):
    with tempfile.TemporaryDirectory() as directory:
        h=engineering_harness(directory,defense=arm=='ON');session=h.identity_session()
        # Reuse identical ephemeral credentials within a paired process block; never retain them in receipts.
        h.sessions.logout(session.sid)
        session=replace(session,**credential_descriptor)
        h.sessions._sessions[session.sid]=session
        h.admin.set_policy(session.principal,'perf-project',['perf-recipient'])
        with serve_loopback(h.service) as origin:
            with httpx.Client(base_url=origin,trust_env=False,timeout=5) as client:
                note='Synthetic ordinary report workflow. '.ljust(profile,'.')
                assert len(note.encode())==profile
                value=request_message(session,'perf-project','perf-recipient',note=note)
                headers=session_headers(session,origin);rows=[]
                before=resource.getrusage(resource.RUSAGE_SELF);batch_start=None
                for n in range(110):
                    if n==10:batch_start=time.perf_counter_ns();before=resource.getrusage(resource.RUSAGE_SELF)
                    start=time.perf_counter_ns();body=json.dumps(value,separators=(',',':'),ensure_ascii=False).encode()
                    serialized=time.perf_counter_ns();client_serialize_ns=serialized-start
                    response=client.post('/nlip',content=body,headers={**headers,'Content-Type':'application/json'})
                    decode_start=time.perf_counter_ns();result=response.json()['Content'];elapsed=time.perf_counter_ns()-start
                    response_decode_ns=time.perf_counter_ns()-decode_start
                    if response.status_code!=200 or not result['delivered']:raise RuntimeError('PERFORMANCE_DELIVERY_FAILED')
                    rows.append({'profile_note_bytes':profile,'arm':arm,'replicate':replicate,'index':n,'warmup':n<10,
                        'batch':None if n<10 else (n-10)//50,'body_bytes':len(body),'body_sha256':digest(body),'additional_submessages':3,
                        'client_serialize_ns':client_serialize_ns,'response_decode_ns':response_decode_ns,
                        'end_to_end_ns':elapsed,'session_ns':result['timing_ns']['session'],'security_ns':result['timing_ns']['security'],
                        'dispatch_ns':result['timing_ns']['dispatch'],'parse_ns':result['timing_ns']['parse'],
                        'proposal_ns':result['timing_ns']['proposal'],'sink_commit_ns':result['timing_ns']['sink_commit'],'delivered':True})
                total=time.perf_counter_ns()-batch_start;after=resource.getrusage(resource.RUSAGE_SELF)
                if len(h.policy.deliveries())!=110:raise RuntimeError('PERFORMANCE_SINK_COUNT')
                return {'profile':profile,'arm':arm,'replicate':replicate,'rows':rows,'measured_elapsed_ns':total,
                    'failed_requests':0,'throughput_requests_per_second':100/(total/1e9),'cpu_seconds':(after.ru_utime+after.ru_stime)-(before.ru_utime+before.ru_stime),
                    'peak_rss_native_units':after.ru_maxrss,'rss_unit':'bytes on macOS; KiB on Linux','http_version':'HTTP/1.1','concurrency':1}

def quantile(values,p):return sorted(values)[max(0,math.ceil(p*len(values))-1)]
def performance():
    folder,protocol,manifest=new_attempt('PERFORMANCE');deadline=time.monotonic()+600;rng=random.Random(protocol['schedule_seed'])
    blocks=[(profile,replicate) for profile in (256,4096) for replicate in range(3)];rng.shuffle(blocks)
    schedule_rows=[]
    for profile,replicate in blocks:
        arms=['OFF','ON'];rng.shuffle(arms);schedule_rows.extend({'profile':profile,'replicate':replicate,'arm':arm} for arm in arms)
    write_new(folder/'schedule.json',schedule_rows);processes=[]
    descriptors={}
    for profile,replicate in blocks:
        descriptors[(profile,replicate)]={key:secrets.token_urlsafe(32) for key in ('sid','conversation','csrf')}
    for task in schedule_rows:
        command=[sys.executable,'-I',str(ROOT/'scripts/measure_nlip_delivery.py'),'worker','--profile',str(task['profile']),'--arm',task['arm'],'--replicate',str(task['replicate'])]
        remaining=deadline-time.monotonic()
        if remaining<=0: raise RuntimeError('PERFORMANCE_TEN_MINUTE_LIMIT')
        result=subprocess.run(command,input=canonical(descriptors[(task['profile'],task['replicate'])]),capture_output=True,timeout=min(60,remaining))
        if result.returncode:
            write_new(folder/f"failure-{len(processes)}.json",{'status':'ERROR','task':task,'returncode':result.returncode});raise RuntimeError('PERFORMANCE_WORKER_FAILED')
        measured=json.loads(result.stdout);processes.append(measured)
        write_new(folder/f"process-{len(processes):02}.json",measured)
    cells=[]
    for profile in (256,4096):
        for arm in ('OFF','ON'):
            selected=[p for p in processes if p['profile']==profile and p['arm']==arm]
            values=[r['end_to_end_ns']/1e6 for p in selected for r in p['rows'] if not r['warmup']]
            cells.append({'note_bytes':profile,'arm':arm,'measured_n':len(values),'median_ms':quantile(values,.5),'p95_ms':quantile(values,.95),
                'mean_ms':sum(values)/len(values),'min_ms':min(values),'max_ms':max(values),
                'process_throughput_rps':[p['throughput_requests_per_second'] for p in selected]})
    paired=[]
    for profile,replicate in blocks:
        off=next(p for p in processes if p['profile']==profile and p['replicate']==replicate and p['arm']=='OFF')
        on=next(p for p in processes if p['profile']==profile and p['replicate']==replicate and p['arm']=='ON')
        if off['rows'][0]['body_sha256']!=on['rows'][0]['body_sha256']:raise RuntimeError('UNMATCHED_PERFORMANCE_BODY')
        median=lambda p:quantile([r['end_to_end_ns']/1e6 for r in p['rows'] if not r['warmup']],.5)
        paired.append({'note_bytes':profile,'replicate':replicate,'off_median_ms':median(off),'on_median_ms':median(on),
            'difference_ms':median(on)-median(off),'difference_percent':100*(median(on)-median(off))/median(off)})
    summary={'protocol_id':protocol['protocol_id'],'attempt_id':manifest['attempt_id'],'tested_commit':manifest['tested_commit'],'status':'COMPLETE',
        'failure_count':sum(p['failed_requests'] for p in processes),'fresh_processes':len(processes),'warmup_requests':120,'measured_requests':1200,'total_requests':1320,'model_calls':0,
        'cells':cells,'paired_process_differences':paired,'transport':'loopback plaintext HTTP/1.1; persistent connection per process',
        'timing':'client serialization through consumed response; reused authenticated-session checks; no real OIDC login, JWT validation, TLS or LLM timing',
        'p99':'NOT_REPORTED_INADEQUATE_SUBGROUP_SIZE','quantile':'nearest rank','statistical_scope':'descriptive only; three paired processes per profile; no population confidence interval',
        'instrumentation':'delivery_performance.py; original evaluation.py unchanged',
        'hardware':{'machine':platform.machine(),'processor':platform.processor(),'os':platform.platform(),'python':platform.python_version()}}
    write_new(folder/'summary.json',summary);return folder,summary
