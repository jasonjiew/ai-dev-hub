"""Static routing and contract evaluator for .agents/skills.

Validates that every skill has valid metadata, negative boundaries (anti-triggers),
expected manual-only flags, and that routing test cases map cleanly without
unexpected overlap. Also rejects Markdown links that leave a skill's own directory
or point to missing files. Standard library only.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]
FORMAT_VERSION = 1


def parse_skill(skill_md: Path) -> dict:
    text = skill_md.read_text(encoding='utf-8-sig')
    match = re.match(r'\A---\n(.*?)\n---(?:\n|$)', text, re.S)
    if not match:
        raise ValueError(f'{skill_md}: missing YAML frontmatter')
    fm = match.group(1)
    name_m = re.search(r'^name:\s*["\']?([^\n"\']+)["\']?\s*$', fm, re.M)
    desc_m = re.search(r'^description:\s*["\']?(.+?)["\']?\s*$', fm, re.M)
    disable_m = re.search(r'^disable-model-invocation:\s*(true|false)\s*$', fm, re.M | re.I)
    if not name_m or not desc_m:
        raise ValueError(f'{skill_md}: missing name or description')
    return {
        'name': name_m.group(1).strip(),
        'description': desc_m.group(1).strip(),
        'disable_model_invocation': bool(disable_m and disable_m.group(1).lower() == 'true'),
        'body_lines': len(text[match.end():].splitlines()),
        'total_lines': len(text.splitlines()),
    }


CODE = re.compile(r'^(`{3,}|~{3,}).*?^\1[^\n]*$|`[^`\n]+`', re.S | re.M)
LINK = re.compile(r'\]\(\s*<?([^)\s>]+)|^\s{0,3}\[[^\]\n]+\]:\s*<?([^\s>]+)', re.M)


def check_links(skill_dir: Path) -> list[str]:
    """Report links that would break once the skill is installed on its own."""
    skill_dir = skill_dir.resolve()
    issues = []
    for md in sorted(skill_dir.rglob('*.md')):
        where = md.relative_to(skill_dir).as_posix()
        text = CODE.sub('', md.read_text(encoding='utf-8-sig'))
        for match in LINK.finditer(text):
            raw = match.group(1) or match.group(2)
            if raw.startswith('#') or re.match(r'(?:https?|mailto):', raw, re.I):
                continue
            target = (md.parent / unquote(raw.split('#', 1)[0])).resolve()
            if not target.is_relative_to(skill_dir):
                issues.append(f'{where}: link leaves the skill directory: {raw} (copy the content into references/)')
            elif not target.exists():
                issues.append(f'{where}: link target not found: {raw}')
    return issues


def evaluate_skills(root: Path, cases_path: Path | None = None) -> dict:
    root = root.resolve()
    skills_dir = root / '.agents/skills'
    skills = {}
    errors: list[str] = []
    for skill_md in sorted(skills_dir.glob('*/SKILL.md')):
        info = parse_skill(skill_md)
        name = info['name']
        if name != skill_md.parent.name:
            errors.append(f'{skill_md.parent.name}: name must match directory')
        if name in skills:
            errors.append(f'{name}: duplicate skill name')
            continue
        if info['total_lines'] > 100:
            errors.append(f'{name}: SKILL.md exceeds 100 lines ({info["total_lines"]})')
        if not (skill_md.parent / 'agents/openai.yaml').is_file():
            errors.append(f'{name}: missing agents/openai.yaml')
        errors.extend(f'{name}: {issue}' for issue in check_links(skill_md.parent))
        skills[name] = info

    cases_file = cases_path or (root / 'workflows/evals/skill-routing-cases.json')
    spec = json.loads(cases_file.read_text(encoding='utf-8-sig'))
    results: list[dict] = []

    covered = set()
    for case in spec.get('skills', []):
        name = case['name']
        if name in covered:
            errors.append(f'{name}: duplicate routing case')
            continue
        covered.add(name)
        if name not in skills:
            errors.append(f'{name}: declared in eval cases but missing from .agents/skills')
            continue
        info = skills[name]
        desc = info['description']
        expected_manual = bool(case.get('disable_model_invocation', False))
        checks_passed = True
        case_issues = []

        if info['disable_model_invocation'] != expected_manual:
            checks_passed = False
            case_issues.append(f'disable-model-invocation expected {expected_manual}, got {info["disable_model_invocation"]}')
        if expected_manual:
            oy = skills_dir / name / 'agents/openai.yaml'
            if not oy.is_file() or not re.search(r'^\s*allow_implicit_invocation:\s*false\s*$', oy.read_text(encoding='utf-8-sig'), re.M | re.I):
                checks_passed = False
                case_issues.append('manual-only skill missing agents/openai.yaml allow_implicit_invocation: false')

        for kw in case.get('must_mention', []):
            if kw.lower() not in desc.lower():
                checks_passed = False
                case_issues.append(f'description missing expected trigger keyword: {kw}')

        for anti in case.get('anti_trigger_markers', []):
            if anti.lower() not in desc.lower():
                checks_passed = False
                case_issues.append(f'description missing anti-trigger boundary: {anti}')

        if not checks_passed:
            errors.extend(f'{name}: {msg}' for msg in case_issues)
        results.append({
            'skill': name,
            'manual_only': info['disable_model_invocation'],
            'positive_prompts': len(case.get('positive_prompts', [])),
            'negative_prompts': len(case.get('negative_prompts', [])),
            'ok': checks_passed,
            'issues': case_issues,
        })

    uncovered = sorted(set(skills) - covered)
    if uncovered:
        errors.append('Uncovered skills in eval suite: ' + ', '.join(uncovered))

    auto_skills = sorted(k for k, v in skills.items() if not v['disable_model_invocation'])
    manual_skills = sorted(k for k, v in skills.items() if v['disable_model_invocation'])

    return {
        'kind': 'skill-eval',
        'format_version': FORMAT_VERSION,
        'ok': not errors,
        'total_skills': len(skills),
        'auto_invocable_skills': auto_skills,
        'manual_only_skills': manual_skills,
        'results': results,
        'errors': errors,
        'meaning': 'Static metadata, boundary and invocation-policy check; run live prompt trials in target client for behavioral recall',
    }


def main(argv=None):
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--cases', type=Path, default=None)
    args = parser.parse_args(argv)
    try:
        report = evaluate_skills(args.root, args.cases)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if report['ok'] else 1
    except (ValueError, OSError, KeyError) as exc:
        print(json.dumps({'kind': 'skill-eval', 'format_version': FORMAT_VERSION, 'error': str(exc)}, ensure_ascii=False, indent=2))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
