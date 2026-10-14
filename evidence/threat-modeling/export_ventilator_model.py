import os
import sys
import json

WORKSPACE_ROOT = os.path.abspath(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
if WORKSPACE_ROOT not in sys.path:
    sys.path.insert(0, WORKSPACE_ROOT)

from hcp.tools.threat_dragon_engine.cli import compile_threat_model
from hcp.tools.threat_dragon_engine.core.validator import validate_topology, validate_schema_with_ajv

# Compile base model
full_model = compile_threat_model('hcp')

# Select only diagrams relevant to ventilator upload:
# 1: D1 hcp-breathe-netty
# 2: D1a 呼吸机上传详细流向
# 5: D4 hcp-breathe
selected_ids = [1, 2, 5]
vent_diagrams = []

for idx, target_id in enumerate(selected_ids):
    dia = full_model['detail']['diagrams'][target_id]
    dia_copy = json.loads(json.dumps(dia))
    dia_copy['id'] = idx
    vent_diagrams.append(dia_copy)
    print(f"Extracted Diagram {idx}: {dia_copy['title']} ({len(dia_copy['cells'])} cells)")

# Count and renumber threats sequentially
t_counter = 0
for d in vent_diagrams:
    for c in d['cells']:
        threats = c.get('data', {}).get('threats', [])
        for t in threats:
            t_counter += 1
            t['number'] = t_counter

vent_model = {
    'version': full_model['version'],
    'summary': {
        'title': 'HCP 呼吸机上传链路安全威胁模型 (Ventilator Upload Threat Model)',
        'owner': 'HCP 安全架构团队',
        'description': '针对呼吸机数据上传链路（含 Netty 实时流、PKI 凭据下发、Kafka 投递与 hcp-breathe 消费处理）的专项 OWASP Threat Dragon 威胁模型。包含 D1 Netty 设备接入、D1a 呼吸机链路细化流向、D4 呼吸微服务治疗与归档等核心架构图。',
        'id': 0
    },
    'detail': {
        'contributors': full_model['detail']['contributors'],
        'diagrams': vent_diagrams,
        'diagramTop': len(vent_diagrams),
        'reviewer': 'AppSec Team',
        'threatTop': t_counter
    }
}

out_file = 'evidence/threat-modeling/ventilator-threat-model.json'
with open(out_file, 'w', encoding='utf-8') as f:
    json.dump(vent_model, f, ensure_ascii=False, indent=2)
print(f"[+] Written to {out_file} with {t_counter} threats.")

# Also copy full platform threat-model.json to evidence for easy access if user wants full
out_full = 'evidence/threat-modeling/threat-model-full.json'
with open(out_full, 'w', encoding='utf-8') as f:
    json.dump(full_model, f, ensure_ascii=False, indent=2)
print(f"[+] Written full model to {out_full}.")

# Validate
valid, errs = validate_topology(vent_model)
print('[+] Topology validation:', 'PASS' if valid else f'FAIL: {errs}')

schema_path = 'hcp/docs/security/threat-model/threat-dragon-v2.schema.json'
s_valid, s_msg = validate_schema_with_ajv(out_file, schema_path)
print('[+] Schema validation:', 'PASS' if s_valid else f'FAIL: {s_msg}')
