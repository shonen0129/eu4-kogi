from pathlib import Path
from textwrap import dedent
import re
import os

source_dir = Path(__file__).resolve().parent
out = source_dir.parent
mod = out / 'kogi_shogunate'
default_game_dir = Path.home() / 'Library/Application Support/Steam/steamapps/common/Europa Universalis IV'
base = Path(os.environ.get('EU4_GAME_DIR', default_game_dir)).expanduser()
loc = {}
events = []
decisions = []
actions = []
panel_actions = {}

def write(rel, contents):
    dest = mod / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(dedent(contents).strip() + '\n', encoding='utf-8')

def tr(key, value):
    assert key not in loc, key
    loc[key] = value
    return key

def decision(key, title, desc, potential, allow, effect, ai='0', major=False):
    tr(key+'_title',title)
    tr(key+'_desc',desc)
    decisions.append(f'''{key} = {{
    major = {'yes' if major else 'no'}
    potential = {{ {potential} }}
    allow = {{ {allow} }}
    effect = {{ {effect} }}
    ai_will_do = {{ factor = {ai} }}
}}''')

def panel_action(key, title, desc, potential, allow, effect, ai='0', major=False):
    # The same gameplay rules drive the player's UI and the AI's existing decision evaluation.
    panel_actions[key] = (potential, allow, effect)
    if ai != '0':
        decision(key, title, desc, 'ai = yes '+potential, allow, effect, ai, major)
    else:
        tr(key+'_title', title)
        tr(key+'_desc', desc)

def event(num, title, desc, options, immediate='', trigger='', hidden=False, province=False):
    eid = f'kogi.{num}'
    tr(eid+'.t', title)
    tr(eid+'.desc', desc)
    kind = 'province_event' if province else 'country_event'
    lines = [f'{kind} = {{\n    id = {eid}\n    title = {eid}.t\n    desc = {eid}.desc\n    picture = COURT_eventPicture\n    is_triggered_only = yes']
    if hidden: lines.append('    hidden = yes')
    if trigger: lines.append('    trigger = { '+trigger+' }')
    if immediate: lines.append('    immediate = { '+immediate+' }')
    if hidden and not options: options = [('記録する。','','',1)]
    for i,(label,cond,effect,ai) in enumerate(options):
        key = tr(eid+'.'+chr(97+i),label)
        lines.append(f'    option = {{\n        name = {key}')
        if cond: lines.append('        trigger = { '+cond+' }')
        lines.extend(['        ai_chance = { factor = '+str(ai)+' }','        '+effect,'    }'])
    lines.append('}')
    events.append('\n'.join(lines))

def action(key,title,desc,visible,allow,effect):
    for suffix,value in [('',title),('_title',title),('_desc',desc),('_tooltip',desc),('_alert_tooltip',title)]:
        tr(key+suffix,value)
    actions.append(f'''{key} = {{
    category = influence
    alert_index = 14
    alert_tooltip = {key}_alert_tooltip
    require_acceptance = no
    is_visible = {{ {visible} }}
    is_allowed = {{ {allow} }}
    on_accept = {{ {effect} }}
}}''')

def described_effect(tooltip, effect):
    # Keep EU4 from printing variable updates and intermediate calculations.
    return f'custom_tooltip = {tooltip} hidden_effect = {{ {effect} }}'

def authority(n):
    key = f'kgi_authority_{"gain" if n > 0 else "loss"}_{abs(n)}_tt'
    if key not in loc:
        change = f'§G＋{n}§!' if n > 0 else f'§R－{abs(n)}§!'
        tr(key, '公儀の権威' + change)
    return described_effect(key, '1020 = { kgi_change_authority = { AMOUNT = '+str(n)+' } }')

descriptor = 'name="Kogi - Shogunate of Japan"\nversion="0.3.0"\nsupported_version="1.37.5.0"\ntags={ "Gameplay" "Events" }\n'
write('descriptor.mod',descriptor)
(out/'kogi_shogunate.mod').write_text(descriptor+'path="mod/kogi_shogunate"\n')

for unit in ('court','politics','orders','war','lifecycle','panel'):
    script = source_dir / (unit+'.py')
    exec(compile(script.read_text(), str(script), 'exec'))

write('events/kgi_court.txt','namespace = kogi\n\n'+'\n\n'.join(events))
write('decisions/kgi_court.txt','country_decisions = {\n'+'\n\n'.join(decisions)+'\n}')
write('common/new_diplomatic_actions/kgi_actions.txt','\n\n'.join(actions))
dest = mod/'localisation/kgi_l_english.yml'
dest.parent.mkdir(exist_ok=True)
dest.write_text('l_english:\n'+''.join(f' {k}:0 "{v}"\n' for k,v in loc.items()), encoding='utf-8-sig')

from formatter import format_generated
format_generated(mod)
