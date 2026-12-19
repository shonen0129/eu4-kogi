import re
import struct
from pathlib import Path
import zipfile
from formatter import TOKENS,parse_all

out=Path(__file__).resolve().parent.parent
mod=out/'kogi_shogunate'
locpath=mod/'localisation/kgi_l_english.yml'
assert locpath.read_bytes().startswith(b'\xef\xbb\xbfl_english:')
keys=re.findall(r'^ ([A-Za-z_0-9.]+):\d+ "[^"\n]*"$',locpath.read_text('utf-8-sig'),re.M)
assert len(keys)==len(set(keys))==len(locpath.read_text('utf-8-sig').splitlines())-1
texts={}
for f in mod.rglob('*.txt'):
    if f.name=='導入と遊び方.txt':continue
    contents=f.read_text()
    parse_all(TOKENS.findall(contents))
    texts[f]=contents
definitions=re.findall(r'(?m)^    id = (kogi\.\d+)$',(mod/'events/kgi_court.txt').read_text())
assert len(definitions)==len(set(definitions))
references=set(re.findall(r'\bid\s*=\s*(kogi\.\d+)\b','\n'.join(texts.values())))
assert references==set(definitions),references-set(definitions)
for f,s in texts.items():
    fields = 'tooltip' if f.parent.name == 'custom_gui' else 'name|title|desc|tooltip|custom_tooltip|alert_tooltip'
    for key in re.findall(r'\b(?:'+fields+r')\s*=\s*(kogi\.[A-Za-z0-9_.]+|kgi_[A-Za-z0-9_]+)\b',s):
        assert key in keys,key
decision_file = (mod/'decisions/kgi_court.txt').read_text()
player_decisions = []
for name,fields in dict(parse_all(TOKENS.findall(decision_file)))['country_decisions']:
    assert {name+'_title',name+'_desc'}<=set(keys),name
    if ('ai','yes') not in dict(fields)['potential']:
        player_decisions.append(name)
assert player_decisions == ['kgi_issue_edict'], player_decisions
# All three routes to a private war must use the same edict, even at reform level zero.
def definitions_in(relative_path):
    return dict(parse_all(TOKENS.findall(texts[mod/'common'/relative_path])))

# Numeric lookups in [Root.…GetValue] are intentional. Raw keys in visible text are not.
variables = set(re.findall(r'\bwhich\s*=\s*(kgi_\w+)', '\n'.join(texts.values())))
assert variables <= set(keys), variables - set(keys)
for value in re.findall(r'^ \w[\w.]*:\d+ "(.+)"$',locpath.read_text('utf-8-sig'),re.M):
    assert 'kgi_' not in re.sub(r'\[[^\]]+\]', '', value), value
for path in ('event_modifiers/kgi_court.txt','event_modifiers/kgi_orders.txt'):
    for name in definitions_in(path):
        assert {name, 'desc_'+name} <= set(keys), name

# EU4 expands scripted effects in previews, including every iteration of a recount.
def check_preview(entries, source):
    for key, value in entries:
        if key in ('hidden_effect', 'hidden_trigger', 'custom_trigger_tooltip', 'potential'):
            continue
        assert key not in ('kgi_count_support', 'kgi_change_authority', 'kgi_accept_ruling'), (source, key)
        if key == 'which':
            assert value not in variables, (source, value)
        if isinstance(value, list):
            check_preview(value, source)

actions = definitions_in('new_diplomatic_actions/kgi_actions.txt')
assert {'kgi_guarantee','kgi_appoint','kgi_petition','kgi_censure'} <= set(actions)
for name, fields in actions.items():
    check_preview(fields, name)
for kind, fields in parse_all(TOKENS.findall(texts[mod/'events/kgi_court.txt'])):
    if kind == 'country_event' and dict(fields).get('hidden') != 'yes':
        check_preview(fields, dict(fields)['id'])
for name, fields in dict(parse_all(TOKENS.findall(decision_file)))['country_decisions']:
    if name in player_decisions:
        check_preview(fields, name)

triggers = definitions_in('scripted_triggers/kgi_court.txt')
assert ('has_global_flag', 'kgi_edict') in triggers['kgi_court']
assert dict(triggers['kgi_daimyo_of']) == {'is_subject_of_type': 'daimyo_vassal', 'is_subject_of': '$LORD$'}
ban = dict(triggers['kgi_private_war'])
assert set(ban) == {'is_subject_of_type', 'overlord'} and ban['is_subject_of_type'] == 'daimyo_vassal'
assert dict(ban['overlord']) == {'kgi_court': 'yes', 'FROM': [('kgi_daimyo_of', [('LORD', 'PREV')])]}
diplomacy = definitions_in('diplomatic_actions/00_diplomatic_actions.txt')
for name in ('declarewar', 'threaten_war'):
    rules = [dict(v) for k,v in diplomacy[name] if k == 'condition' and dict(v).get('tooltip') == 'kgi_ban_tt']
    assert len(rules) == 1 and rules[0]['potential'] == [('kgi_private_war', 'yes')]
    assert rules[0]['allow'] == [('always', 'no')]
sengoku = dict(definitions_in('cb_types/00_cb_types.txt')['cb_sengoku'])
assert ('NOT', [('kgi_private_war', 'yes')]) in sengoku['prerequisites']

# The survey is cumulative. Refreshes must never repeat the one-time land registration.
modifiers = definitions_in('event_modifiers/kgi_court.txt')
assert dict(modifiers['kgi_survey']) == {'local_tax_modifier': '0.10', 'local_unrest': '-1'}
assert dict(modifiers['kgi_assurance']) == {'liberty_desire': '-5'}
assert ('check_variable', [('which', 'kgi_reforms'), ('value', '1')]) in dict(triggers['kgi_survey_active'])['1020']
effects = definitions_in('scripted_effects/kgi_reforms.txt')
def effect_keys(entries):
    for key,value in entries:
        yield key
        if isinstance(value, list):
            yield from effect_keys(value)

refresh = set(effect_keys(effects['kgi_refresh_court']))
assert {'kgi_sync_survey', 'kgi_sync_assurance'} <= refresh
assert not refresh.intersection({'set_province_flag', 'kgi_change_authority', 'add_liberty_desire'})
assert 'set_province_flag' in effect_keys(effects['kgi_enact_reform_1'])
assert {'remove_country_modifier', 'remove_province_modifier'} <= set(effect_keys(effects['kgi_clear_court_bonuses']))

# Standing effects must stack on the shogun even if there is no subject to iterate over.
assert dict(modifiers['kgi_service']) == {'land_forcelimit_modifier': '0.05'}
assert dict(modifiers['kgi_laws']) == {'stability_cost_modifier': '-0.10'}
assert dict(modifiers['kgi_compact']) == {
    'diplomatic_reputation': '1', 'vassal_income': '0.10', 'governing_capacity_modifier': '0.10',
}
court = next(v for k,v in effects['kgi_refresh_court']
             if k == 'if' and dict(v)['limit'] == [('kgi_court', 'yes')])
cleanup = effects['kgi_clear_court_bonuses']
def minimum_stage(stage):
    return [('check_variable', [('which', 'kgi_reforms'), ('value', str(stage))])]

for stage, name in enumerate(('kgi_service', 'kgi_laws', 'kgi_compact'), 2):
    grant = ('add_country_modifier', [('name', name), ('duration', '-1')])
    limits = [dict(v)['limit'] for k,v in court if k == 'if' and grant in v]
    expected = [('1020', minimum_stage(stage)), ('NOT', [('has_country_modifier', name)])]
    assert limits == [expected], name
    assert any(k == 'if' and ('remove_country_modifier', name) in v for k,v in cleanup), name

on_actions = definitions_in('on_actions/kgi_court.txt')
succession = dict(dict(on_actions['on_new_monarch'])['if'])
assert succession['limit'] == [('kgi_court', 'yes')]
change = dict(succession['1020'])
assert dict(change['if'])['limit'] == minimum_stage(3)
for branch, loss in [('if', '-5'), ('else', '-10')]:
    assert dict(change[branch])['kgi_change_authority'] == [('AMOUNT', loss)]

# An order and its special measure have separate payment points. Both must
# recheck their own conditions, even when a button was drawn on an older frame.
order_rules = definitions_in('scripted_triggers/kgi_orders.txt')
order_effects = definitions_in('scripted_effects/kgi_orders.txt')
order_modifiers = definitions_in('event_modifiers/kgi_orders.txt')
order_bonuses = {
    'farms': {'development_cost': '-0.05'},
    'shipping': {'trade_efficiency': '0.05', 'global_ship_trade_power': '0.15'},
    'thrift': {'advisor_cost': '-0.10', 'build_cost': '-0.10'},
    'army': {'manpower_recovery_speed': '0.15'},
    'fleet': {'naval_morale': '0.10', 'global_ship_recruit_speed': '-0.15'},
    'relief': {'global_unrest': '-2'},
    'lords': {'reduced_liberty_desire': '10', 'diplomatic_reputation': '1'},
}
order_codes = tuple(order_bonuses)
assert ('kgi_sync_rank','yes') in court and ('kgi_sync_term','yes') in court
assert ('kgi_clear_government','yes') in cleanup
assert ('kgi_court','yes') in order_rules['kgi_may_issue']
assert ('kgi_term_available','yes') in dict(order_rules['kgi_may_issue'])['1020']
assert ('check_variable',[('which','kgi_authority'),('value','10')]) in dict(order_rules['kgi_may_issue'])['1020']
assert ('kgi_term_live','yes') in order_rules['kgi_special_open']
expiry = [('had_province_flag', [('flag','kgi_order_date'),('days','1825')])]
assert dict(order_rules['kgi_term_live'])['NOT'] == expiry
# Lock both sides of every band, including the neutral band without a modifier.
upper = None
for code, floor, values in [
    ('peace',80,{'legitimacy':'1','global_unrest':'-1'}),
    ('strong',60,{'legitimacy':'0.5'}),
    ('normal',30,{}),
    ('weak',10,{'global_unrest':'1'}),
    ('crisis',0,{'global_unrest':'2','diplomatic_reputation':'-1'}),
]:
    key = 'kgi_rank_'+code
    lower = [('check_variable', [('which','kgi_authority'),('value',str(floor))])]
    assert order_rules[key+'_active'] == lower + ([('NOT',upper)] if upper else [])
    assert dict(order_modifiers.get(key,[])) == values
    upper = lower

assert order_rules['kgi_term_available'] == [('has_global_flag', 'kgi_edict')] + minimum_stage(4)
assert ('kgi_term_live','no') in dict(order_rules['kgi_may_issue'])['1020']
assert ('has_province_flag','kgi_special_authorized') in order_rules['kgi_special_open']
assert ('NOT',[('has_province_flag','kgi_special_used')]) in order_rules['kgi_special_open']
cost = ('kgi_change_authority', [('AMOUNT','-10')])
for code in order_codes:
    modifier = 'kgi_order_'+code
    assert dict(order_modifiers[modifier]) == order_bonuses[code]
    issue = dict(dict(order_effects['kgi_issue_'+code])['if'])
    assert issue['limit'] == [('kgi_may_issue','yes')]
    assert dict(issue['add_country_modifier']) == {'name':modifier,'duration':'1825'}
    term = issue['1020']
    assert ('set_province_flag',modifier) in term and term.count(cost) == 1
    qualify = dict(term)['if']
    assert dict(qualify)['limit'] == [('check_variable',[('which','kgi_authority'),('value','60')])]
    assert ('set_province_flag','kgi_special_authorized') in qualify
    assert term.index(('if',qualify)) < term.index(cost)
    assert dict(dict(term)['province_event']) == {'id':'kogi.90','days':'1825'}
    assert ('kgi_court','yes') in order_rules['kgi_can_reward_'+code]
    ready = dict(order_rules['kgi_can_reward_'+code])['1020']
    assert ('kgi_special_open','yes') in ready and ('has_province_flag',modifier) in ready
    assert ('has_province_flag','kgi_special_ready') in ready
    assert ('check_variable',[('which','kgi_authority'),('value','10')]) in ready
    reward = dict(dict(order_effects['kgi_reward_'+code])['if'])
    assert reward['limit'] == [('kgi_can_reward_'+code,'yes')]
    assert reward['1020'].count(cost) == 1
    assert ('set_province_flag','kgi_special_used') in reward['1020']
    assert ('clr_province_flag',modifier) in order_effects['kgi_close_term']
assert 'add_base_production' in effect_keys(order_effects['kgi_reward_farms'])
event_data = {dict(v)['id']: v for k,v in parse_all(TOKENS.findall(texts[mod/'events/kgi_court.txt']))
              if k in ('country_event','province_event')}
for number, goal in [(14,'port'),(15,'store'),(16,'road'),(61,'defence'),(62,'expedition')]:
    assert 'kgi_complete_'+goal in effect_keys(event_data[f'kogi.{number}'])
assert ('kgi_close_term','yes') in dict(event_data['kogi.90'])['immediate']
assert dict(event_data['kogi.90'])['trigger'] == [('province_id','1020')] + expiry
for number in (63,64,65,66,67,68,69):
    assert {'kgi_complete_defence','kgi_complete_expedition'}.isdisjoint(effect_keys(event_data[f'kogi.{number}']))

# Each EU4 scripted widget has one layout node and one matching script binding.
def widgets(entries):
    for kind,fields in entries:
        if not isinstance(fields,list):continue
        props=dict(fields)
        if props.get('name') == '"kgi_panel_window"':
            # Keep the country's tabs on the left and the minimap controls on
            # the right usable at the game's minimum 1280 x 720 HUD size.
            assert props['orientation'] == '"UPPER_LEFT"'
            pos = dict(props['position'])
            size = dict(props['size'])
            assert int(pos['x']) >= 552
            assert int(pos['x']) + int(size['x']) <= 1280 - 284
            assert int(pos['y']) + int(size['y']) <= 720 - 58
        if props.get('name','').strip('"').startswith('kgi_'):
            for field in ('text','buttonText'):
                if field in props:assert props[field].strip('"') in keys,props[field]
            if props.get('scripted')=='yes':yield props['name'].strip('"'),kind
        yield from widgets(fields)

layout = parse_all(TOKENS.findall((mod/'interface/topbar.gui').read_text()))
layout_widgets = list(widgets(layout))
assert not (mod/'interface/menubar.gui').exists(), 'The standard institution row must use the game layout'
row_rules = dict(parse_all(TOKENS.findall((mod/'common/scripted_triggers/kgi_institution_row.txt').read_text())))
counter = dict(row_rules['kgi_visible_institutions_at_least'])['calc_true_if']
# EU4 counts the clauses of an unwrapped scope separately. Each icon must count once.
assert [key for key, _ in counter] == ['amount'] + ['OR'] * 8
assert dict(counter)['amount'] == '$COUNT$'
slots = [key for key, kind in layout_widgets if key.startswith('kgi_institution_slot_') and kind == 'windowType']
assert slots == [f'kgi_institution_slot_{i}' for i in range(9)]
sprite_types = dict(parse_all(TOKENS.findall((mod/'interface/kgi_council.gfx').read_text())))['spriteTypes']
sprite = dict(dict(sprite_types)['spriteType'])
assert sprite['name'] == '"GFX_kgi_council"'
texture = (mod/sprite['texturefile'].strip('"')).read_bytes()
assert texture[:4] == b'DDS ' and struct.unpack_from('<II',texture,12) == (40,41)
bindings = parse_all(TOKENS.findall((mod/'common/custom_gui/kgi_panel.txt').read_text()))
buttons = {dict(v)['name']:dict(v) for k,v in bindings if k == 'custom_button'}
for code in order_codes:
    for button, action in [('kgi_choose_'+code, 'kgi_issue_'+code),
                           ('kgi_active_'+code+'_special', 'kgi_reward_'+code)]:
        assert buttons[button]['effect'] == [('hidden_effect',[(action,'yes')])]
for kind, fields in bindings:
    if kind == 'custom_button':
        check_preview(fields, dict(fields)['name'])
gui_types = {'custom_window':'windowType','custom_button':'guiButtonType','custom_text_box':'instantTextBoxType'}
assert sorted(layout_widgets) == sorted((dict(fields)['name'],gui_types[kind]) for kind,fields in bindings)
assert len(dict(layout_widgets)) == len(layout_widgets)
for key,kind in layout_widgets:
    if kind=='instantTextBoxType':assert key in keys,key
assert not any(bad in s for s in texts.values() for bad in ['kcheck.','COURT PASS','COURT TEST'])
print(f'{len(texts)} script files, {len(definitions)} events, {len(keys)} localization keys verified')
version=re.search(r'(?m)^version="([0-9.]+)"$',(mod/'descriptor.mod').read_text())[1]
assert (mod/'導入と遊び方.txt').read_text().splitlines()[0].endswith('　'+version)
files=[out/'kogi_shogunate.mod']+sorted(p for p in mod.rglob('*') if p.is_file() and not p.name.startswith('.'))
contents = {f.relative_to(out).as_posix(): f.read_bytes() for f in files}
def package(suffix, entries):
    archive = out/f'Kogi-Shogunate-{version}{suffix}.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for name,data in entries.items():z.writestr(name,data)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None and set(z.namelist())==set(entries)
        assert all(z.read(name)==data for name,data in entries.items())
    print(f'{len(entries)} files verified in {archive.name}')

package('', contents)
# Only this build needs the Mac translation supplement's topbar to load first.
jp_contents = contents.copy()
for descriptor in ('kogi_shogunate.mod','kogi_shogunate/descriptor.mod'):
    jp_contents[descriptor] += b'dependencies={ "JPMOD Mac: Translation Supplement" }\n'
package('-JPMOD-Mac', jp_contents)
