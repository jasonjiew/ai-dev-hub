"""Static routing and contract evaluator for .agents/skills.

Validates that every skill has valid metadata, negative boundaries (anti-triggers),
expected manual-only flags, and that routing test cases map cleanly without
unexpected overlap. Also rejects Markdown links that leave a skill's own directory
or point to missing files. Use --trials separately to compare recorded outcomes.
Standard library only.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import unicodedata
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]
FORMAT_VERSION = 1


def implicit_policy(path: Path) -> bool:
    """Read the repository's block-style policy mapping, rejecting ambiguous forms."""
    section = None
    policy_seen = False
    value = None
    for line in path.read_text(encoding='utf-8-sig').splitlines():
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        if not line[0].isspace():
            section = line.partition(':')[0].strip(' "\'')
            if section == 'policy':
                if policy_seen or not re.fullmatch(r'policy:\s*(#.*)?', line):
                    raise ValueError('expected one block-style policy mapping')
                policy_seen = True
                continue
        if section == 'policy' or re.match(r'''^\s*["']?allow_implicit_invocation\b''', line):
            field = re.fullmatch(r' +allow_implicit_invocation: +(true|false)(?: +#.*)? *', line)
            if section != 'policy' or not field or value is not None:
                raise ValueError('expected one boolean policy.allow_implicit_invocation')
            value = field[1] == 'true'
    if section is None:
        raise ValueError('empty agents/openai.yaml')
    if policy_seen and value is None:
        raise ValueError('empty invocation policy')
    return True if value is None else value


def prompts(case: dict, key: str, issues: list[str]) -> set[str]:
    values = case.get(key)
    if not isinstance(values, list) or not values or not all(isinstance(x, str) and x.strip() for x in values):
        issues.append(f'{key} must contain non-empty strings')
        return set()
    normalized = {' '.join(unicodedata.normalize('NFKC', x).casefold().split()) for x in values}
    if len(normalized) != len(values):
        issues.append(f'duplicate prompts in {key}')
    return normalized


def parse_skill(skill_md: Path) -> dict:
    text = skill_md.read_text(encoding='utf-8-sig')
    match = re.match(r'\A---\n(.*?)\n---(?:\n|$)', text, re.S)
    if not match:
        raise ValueError(f'{skill_md}: missing YAML frontmatter')
    fm = match.group(1)
    name_m = re.search(r'^name:[ \t]*["\']?([^\n"\']+)["\']?[ \t]*$', fm, re.M)
    desc_m = re.search(r'^description:[ \t]*["\']?(.+?)["\']?[ \t]*$', fm, re.M)
    flags = re.findall(r'^disable-model-invocation:[ \t]*(.*)$', fm, re.M)
    if len(flags) > 1 or (flags and flags[0].strip() not in ('true', 'false')):
        raise ValueError(f'{skill_md}: expected one boolean disable-model-invocation')
    if not name_m or not desc_m or not desc_m.group(1).strip(' "\''):
        raise ValueError(f'{skill_md}: missing name or description')
    return {
        'name': name_m.group(1).strip(),
        'description': desc_m.group(1).strip(),
        'disable_model_invocation': bool(flags and flags[0].strip() == 'true'),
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
        source = md.read_text(encoding='utf-8-sig')
        text = CODE.sub('', source)
        # Include paths in prose and commands, but don't interpret example links as commands.
        plain = unquote(LINK.sub(' ', source)).replace('\\', '/')
        for raw in re.findall(r"""(?<![\w./])(?:[\w.-]+/)*\.\./[^\s\x60<>"'()\[\]]*""", plain):
            if not (md.parent / raw).resolve().is_relative_to(skill_dir):
                issues.append(f'{where}: relative path leaves the skill directory: {raw}')
        for match in LINK.finditer(text):
            raw = match.group(1) or match.group(2)
            if raw.startswith('#') or re.match(r'(?:https?|mailto):', raw, re.I):
                continue
            target = (md.parent / unquote(raw.split('#', 1)[0]).replace('\\', '/')).resolve()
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
    for folder in skills_dir.iterdir():
        if folder.is_dir() and not (folder / 'SKILL.md').is_file():
            errors.append(f'{folder.name}: missing SKILL.md')
    for skill_md in sorted(skills_dir.glob('*/SKILL.md')):
        info = parse_skill(skill_md)
        name = info['name']
        if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', name) or len(name) > 64:
            errors.append(f'{name}: invalid skill name')
        if name != skill_md.parent.name:
            errors.append(f'{skill_md.parent.name}: name must match directory')
        if name in skills:
            errors.append(f'{name}: duplicate skill name')
            continue
        if info['total_lines'] > 100:
            errors.append(f'{name}: SKILL.md exceeds 100 lines ({info["total_lines"]})')
        errors.extend(f'{name}: {issue}' for issue in check_links(skill_md.parent))
        skills[name] = info

    cases_file = cases_path or (root / 'workflows/evals/skill-routing-cases.json')
    spec = json.loads(cases_file.read_text(encoding='utf-8-sig'))
    if not isinstance(spec, dict) or not isinstance(spec.get('skills'), list):
        raise ValueError('routing suite must contain a skills array')
    results: list[dict] = []
    if not skills:
        errors.append('no skills discovered')
    auto_prompts = {}

    covered = set()
    for case in spec['skills']:
        if not isinstance(case, dict) or not isinstance(case.get('name'), str):
            raise ValueError('each routing case needs a skill name')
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
        expected_manual = case.get('disable_model_invocation', False)
        case_issues = []
        if not isinstance(expected_manual, bool):
            case_issues.append('disable_model_invocation must be a boolean')
        positive = prompts(case, 'positive_prompts', case_issues)
        negative = prompts(case, 'negative_prompts', case_issues)
        if positive & negative:
            case_issues.append('positive and negative prompts overlap')
        if not expected_manual:
            for prompt in sorted(positive):
                owner = auto_prompts.setdefault(prompt, name)
                if owner != name:
                    case_issues.append(f'positive prompt also assigned to {owner}: {prompt}')

        if info['disable_model_invocation'] != expected_manual:
            case_issues.append(f'disable-model-invocation expected {expected_manual}, got {info["disable_model_invocation"]}')
        oy = skills_dir / name / 'agents/openai.yaml'
        if oy.is_file():
            try:
                if implicit_policy(oy) != (not expected_manual):
                    case_issues.append('policy.allow_implicit_invocation conflicts with routing cases')
            except ValueError as exc:
                case_issues.append(str(exc))
        else:
            case_issues.append('missing agents/openai.yaml')

        for key, label in [('must_mention', 'expected trigger keyword'),
                           ('anti_trigger_markers', 'anti-trigger boundary')]:
            markers = case.get(key, [])
            if not isinstance(markers, list) or not all(isinstance(x, str) and x.strip() for x in markers):
                case_issues.append(f'invalid {key} list')
                continue
            for marker in markers:
                if marker.lower() not in desc.lower():
                    case_issues.append(f'description missing {label}: {marker}')

        if case_issues:
            errors.extend(f'{name}: {msg}' for msg in case_issues)
        results.append({
            'skill': name,
            'manual_only': info['disable_model_invocation'],
            'positive_prompts': len(positive),
            'negative_prompts': len(negative),
            'ok': not case_issues,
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
    parser.add_argument('--root', type=Path)
    parser.add_argument('--cases', type=Path, default=None)
    parser.add_argument('--trials', type=Path, help='Compare recorded A/B or A/B/C trials from a JSON plan')
    args = parser.parse_args(argv)
    if args.trials is not None:
        if args.root or args.cases:
            parser.error('--trials cannot be combined with static checks --root or --cases')
        compare = ROOT / '.agents/skills/workflow-debug/scripts/compare_trials.py'
        return subprocess.call([sys.executable, '-B', str(compare), str(args.trials)])
    try:
        report = evaluate_skills(args.root or ROOT, args.cases)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if report['ok'] else 1
    except (ValueError, OSError, KeyError) as exc:
        print(json.dumps({'kind': 'skill-eval', 'format_version': FORMAT_VERSION, 'error': str(exc)}, ensure_ascii=False, indent=2))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
