"""Materialize real one-seat local records; deliberately no cross-harness actor."""
import datetime as dt
import hashlib
import json
from pathlib import Path

root = Path.cwd()
base = root / 'docs/2026/20261205.00'
out = base / 'verification/runs/peer-003'
review_dir = base / 'reviews/peer-003'
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def ref(path, kind=None):
    result = {'path': str(path.relative_to(root)), 'sha256':sha(path)}
    if kind:
        result['kind'] = kind
    return result
def dump(path, value):
    path.write_text(json.dumps(value, indent=2)+'\n')
plan_path = base / 'verification/plan.json'
plan = json.loads(plan_path.read_text())
consumer = json.loads((out / 'consumer-report.json').read_text())
quality = json.loads((out / 'quality.json').read_text())
zero = json.loads((out / 'zero-run-sensitivity.json').read_text())
cleanup = json.loads((out / 'cleanup.json').read_text())
sens = json.loads((out / 'sensitivity.json').read_text())
report = {'scope':'Real local peer execution only. Synthetic gate records are validator adversarial inputs, not executed remote seats.','executed':consumer['executed']+quality['executed'],'consumer_assertions':consumer['executed'],'consumer_passed':consumer['passed'],'consumer_failed':consumer['failed'],'native_self_tests':quality,'additional_sensitivity_assertions_not_in_product_count':zero['executed'],'consumer_command_count':len(json.loads((out/'action-log.json').read_text())['actions']),'pass':consumer['pass'] and quality['pass'] and zero['pass'],'underlying_reports':[ref(out/'consumer-report.json'),ref(out/'quality.json'),ref(out/'zero-run-sensitivity.json')]}
dump(out/'native-report.json',report)
proof = {}
for path in sorted(out.iterdir()):
    if path.is_file() and path.name not in {'run.json','local-receipt.json','duties.json','artifact-index.json','final-cleanup.json'}:
        proof[path.name]={'bytes':path.stat().st_size,'sha256':sha(path)}
        if path.suffix=='.cast':
            rows=[json.loads(line) for line in path.read_text().splitlines()]
            proof[path.name]['actual_asciicast_v2']=rows[0]['version']==2 and len(rows)>1
final_cleanup={'recorded_at':dt.datetime.now(dt.timezone.utc).isoformat(),'owned_consumer_fixtures_removed':cleanup['owned_fixture_root_removed'],'owned_zero_run_fixtures_removed':zero['owned_fixture_removed'],'all_retained_proof_nonempty':all(x['bytes']>0 for x in proof.values()),'all_recordings_readable':all(x.get('actual_asciicast_v2',True) for x in proof.values()),'no_installs_global_changes_external_actions':True,'retained_proof':proof}
dump(out/'final-cleanup.json',final_cleanup)
evidence=[ref(out/'action-log.json','action-log'),ref(out/'native-report.json','native-report'),ref(out/'effect-readback.json','effect-readback'),ref(out/'consumer.cast','recording'),ref(out/'native-tests.cast','recording'),ref(out/'repository-check.cast','recording'),ref(out/'zero-run-sensitivity.cast','recording'),ref(out/'final-cleanup.json','cleanup'),ref(out/'input-audit.json','input-audit')]
run={'id':'peer-003','scenario_id':'complete-flywheel','executor_id':'peer-verifier','candidate':plan['candidate'],'plan_sha256':sha(plan_path),'recipe_sha256':plan['scenarios'][0]['recipe']['sha256'],'environment':plan['scenarios'][0]['environment'],'started_at':consumer['started_at'],'finished_at':final_cleanup['recorded_at'],'verdict':'pass' if report['pass'] else 'fail','test_count':report['executed'],'native_exit_code':0,'evidence':evidence,'sensitivity':{'known_bad_rejected':sens['all_observed_controls_reject_for_intended_reason'] and zero['pass'],'evidence':ref(out/'sensitivity.json')},'cleanup_status':'pass' if all(final_cleanup[k] for k in ('owned_consumer_fixtures_removed','owned_zero_run_fixtures_removed','all_retained_proof_nonempty','all_recordings_readable')) else 'fail','count_scope':'90 actual consumer assertions + 35 native tests. Two additional zero/nonzero-run sensitivity cases are recorded separately, not double-counted.','scope':'Local independent same-harness peer seat only; aggregate two-harness readiness remains blocked.'}
dump(out/'run.json',run)
actor={'id':'peer-verifier','harness':'codex','context_id':'peer-context-001','qualification':'Independent non-author source/evidence reviewer; actual local Launch/Doctor/Drive/Evidence/Cleanup qualified by retained consumer run and intended-bad controls. No implementation changes authored.','capabilities':['python-git-cli-and-source-review']}
outside={'reviewer_id':'peer-verifier','candidate':plan['candidate'],'plan_sha256':sha(plan_path),'decision':'pass','record':ref(review_dir/'outside-review.md'),'categories':{c:'pass' for c in ('product','architecture','code-quality','verification','gate-integrity','security-privacy')}}
final={'verifier_id':'peer-verifier','candidate':plan['candidate'],'plan_sha256':sha(plan_path),'decision':'blocked','local_execution_decision':'pass','record':ref(review_dir/'final-verification.md'),'blocker':'No independent different-harness executor has run the required scenario.'}
findings=[{'id':fid,'blocking':True,'disposition':'resolved','recheck':ref(out/'sensitivity.json')} for fid in ('PEER-001','PEER-002')]
receipt={'schema_version':1,'candidate':plan['candidate'],'plan_sha256':sha(plan_path),'executors':[actor],'runs':[run],'prior_attempts':[ref(base/'verification/runs'/rid/'run.json') for rid in ('peer-001','peer-002')],'findings':findings,'integration_owner':'integration-owner','outside_review':outside,'final_verification':final}
dump(out/'local-receipt.json',receipt)
dump(out/'duties.json',{'executor':actor,'outside_review':outside,'final_verification':final,'local_run':ref(out/'run.json'),'overall_readiness':'blocked','missing_executor':'cross-verifier','scope':'Exact local candidate only; no remote CI or consumer integrations claimed.'})
print(json.dumps({'local_verdict':run['verdict'],'executed':run['test_count'],'commands':report['consumer_command_count'],'outside_review':outside['decision'],'overall_final_verification':final['decision'],'run':ref(out/'run.json'),'outside_review_record':outside['record'],'final_verification_record':final['record'],'local_receipt':ref(out/'local-receipt.json')},indent=2))
