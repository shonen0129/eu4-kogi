# EU4 1.37 supports scripted windows and controls under the topbar (ROOT = player).
gui_definitions = []
panel_widgets = []
member = 'kgi_institution_member = yes'
panel_open = 'has_country_flag = kgi_panel_open'
page_filter = ''

def gui_rule(kind, name, potential, extra=''):
    if page_filter:
        potential = page_filter+' '+potential
    gui_definitions.append(f'{kind} = {{ name = {name} potential = {{ {potential} }} {extra} }}')

def panel_text(key, value, x, y, width, *, font='vic_18', align='left', visible=None):
    tr(key, value)
    scripted = ''
    if visible is not None or page_filter:
        gui_rule('custom_text_box', key, visible or '')
        scripted = 'scripted = yes'
    panel_widgets.append(f'''instantTextBoxType = {{
        name = "{key}" {scripted} position = {{ x = {x} y = {y} }}
        font = "{font}" text = "{key}" format = {align} maxWidth = {width} maxHeight = 34
        borderSize = {{ x = 0 y = 0 }} fixedsize = yes alwaystransparent = yes
    }}''')

def panel_button(key, caption, tip, visible, allow, effect, x, y, sprite, orientation='UPPER_LEFT'):
    text = f'buttonText = "{tr(key+"_label", caption)}" buttonFont = "vic_18"' if caption else ''
    gui_rule('custom_button', key, visible,
             f'trigger = {{ {allow} }} effect = {{ {effect} }} tooltip = {tip}')
    sound = 'clicksound = click' if effect else ''
    return f'''guiButtonType = {{
        name = "{key}" scripted = yes position = {{ x = {x} y = {y} }}
        orientation = "{orientation}" quadTextureSprite = "{sprite}"
        {text} {sound}
    }}'''

def panel_control(key, label, x, y, sprite='GFX_button_straight_152_32', close=False):
    potential, allow, effect = panel_actions[key]
    close_effect = 'clr_country_flag = kgi_panel_open' if close else ''
    # Clicking a stale control must still satisfy its role, stage and payment requirements.
    guarded = f'if = {{ limit = {{ {potential} {allow} }} {close_effect} {effect} }}'
    panel_widgets.append(panel_button(key+'_gui', label, key+'_desc', potential, allow, guarded, x, y, sprite))

launch_tip = tr('kgi_panel_entry_tt', '公儀評定　権威 [1020.kgi_authority.GetValue]／100。クリックで評定を開閉する。')
write('common/scripted_effects/kgi_panel.txt', '''kgi_toggle_panel = {
    if = { limit = { has_country_flag = kgi_panel_open } clr_country_flag = kgi_panel_open }
    else = {
        if = { limit = { kgi_court = yes } kgi_refresh_court = yes }
        else = { overlord = { kgi_refresh_court = yes } }
        set_country_flag = kgi_panel_open
    }
}''')
# Vanilla packs these eight kinds of membership button from right to left.
# Native government and religious reforms share a button. The revolution target
# must know our capital; for the two empires the discovery check runs the other way.
stock_buttons = [
    'AND = { uses_papacy = yes papacy_active = yes }',
    'emperor = { capital_scope = { has_discovered = ROOT } }',
    'has_factions = yes',
    'AND = { revolution_target_exists = yes capital_scope = { revolution_target = { has_discovered = PREV } } }',
    '''OR = { is_native_tribe = yes AND = { has_dlc = "El Dorado"
        OR = { religion = inti religion = nahuatl religion = mesoamerican_religion } } }''',
    'has_parliament = yes',
    'uses_blessings = yes',
    '''AND = { has_saved_global_event_target = EmperorOfChina event_target:EmperorOfChina = {
        is_emperor_of_china = yes capital_scope = { has_discovered = ROOT } } }''',
]
# calc_true_if counts individual successful clauses inside AND and scope blocks.
# An OR operand contributes exactly one when its complete visibility rule passes.
write('common/scripted_triggers/kgi_institution_row.txt',
      '''kgi_institution_member = {
          OR = { kgi_court = yes AND = { is_subject_of_type = daimyo_vassal overlord = { kgi_court = yes } } }
      }
      kgi_visible_institutions_at_least = { calc_true_if = { amount = $COUNT$\n'''
      + '\n'.join('OR = { '+button+' }' for button in stock_buttons) + '\n} }')

launchers = []
for count in range(len(stock_buttons) + 1):
    slot = f'kgi_institution_slot_{count}'
    bounds = []
    if count:
        bounds.append(f'kgi_visible_institutions_at_least = {{ COUNT = {count} }}')
    if count < len(stock_buttons):
        bounds.append(f'NOT = {{ kgi_visible_institutions_at_least = {{ COUNT = {count+1} }} }}')
    gui_rule('custom_window', slot, member + ' ' + ' '.join(bounds))
    medallion = panel_button(f'kgi_panel_entry_{count}', '', launch_tip, 'always = yes', '',
                             'hidden_effect = { kgi_toggle_panel = yes }', 2, 0, 'GFX_kgi_council')
    number = tr(f'kgi_institution_authority_{count}', '[1020.kgi_authority.GetValue]')
    gui_rule('custom_text_box', number, 'always = yes')
    launchers.append(f'''windowType = {{
    name = "{slot}" scripted = yes orientation = "LOWER_RIGHT"
    position = {{ x = {-362 - 45*count} y = -57 }} size = {{ x = 47 y = 58 }} moveable = 0
    iconType = {{ name = "kgi_institution_bg" spriteType = "GFX_menubar_floating_bg"
        position = {{ x = 0 y = 22 }} alwaystransparent = yes }}
    instantTextBoxType = {{ name = "{number}" scripted = yes text = "{number}"
        position = {{ x = -2 y = 40 }} font = "vic_18" format = centre
        maxWidth = 50 maxHeight = 32 borderSize = {{ x = 0 y = 0 }} alwaystransparent = yes }}
    {medallion}
}}''')
write('interface/kgi_council.gfx', '''
spriteTypes = {
    spriteType = {
        name = "GFX_kgi_council"
        texturefile = "gfx/interface/kgi_council.dds"
        effectFile = "gfx/FX/buttonstate.lua"
    }
}''')
gui_rule('custom_window','kgi_panel_window',member+' '+panel_open)
panel_widgets.append('iconType = { name = "kgi_panel_bg" spriteType = "GFX_faction_window_bg" position = { x = 0 y = 0 } scale = 0.75 }')
panel_text('kgi_panel_title','公儀評定',40,8,358,font='vic_29',align='centre')
panel_widgets.append(panel_button('kgi_panel_close','',tr('kgi_panel_close_tt','公儀評定を閉じる。'),
                                  'always = yes','always = yes','clr_country_flag = kgi_panel_open',
                                  395,8,'GFX_button_close'))

for key,title,value,x in [
    ('authority','公儀の権威','[1020.kgi_authority.GetValue] / 100',21),
    ('projects','完了した普請','[1020.kgi_projects.GetValue] 件',155),
    ('reforms','施行済みの改革','[1020.kgi_reforms.GetValue] / 4',289)
]:
    if key != 'authority':
        panel_text('kgi_panel_'+key+'_heading',title,x,50,128,align='centre')
    panel_text('kgi_panel_'+key+'_value',value,x,72,128,font='vic_29',align='centre',visible='always = yes')

rank_tip = tr('kgi_rank_tip', '§Y公儀の権威§!\\n'+'\\n'.join(loc['kgi_rank_'+code+'_tt'] for code,*_ in ranks)
              +'\\n幕藩体制の確立後、発令時に権威60以上なら特別措置を実施できる。')
for code,lower,title,benefit,modifier in ranks:
    panel_text('kgi_header_'+code,'権威・'+title,21,50,128,align='centre',
               visible='1020 = { kgi_rank_'+code+'_active = yes }')
panel_widgets.append(panel_button('kgi_rank_hover','',rank_tip,'always = yes',
                                  'hidden_trigger = { always = no }','',35,48,'GFX_ledger_invisible_button'))

finished = '1020 = { kgi_term_available = yes }'
before_final = '1020 = { kgi_term_available = no }'
show_orders = 'has_country_flag = kgi_view_orders'
show_ledger = 'has_country_flag = kgi_view_accounts'
show_reforms = 'NOT = { '+show_orders+' } NOT = { '+show_ledger+' }'
clear_page = 'clr_country_flag = kgi_view_orders clr_country_flag = kgi_view_accounts '
for tab,label,x,selected,action in [
        ('reforms','幕府改革',32,show_reforms,''),
        ('orders','御触書',167,show_orders,'set_country_flag = kgi_view_orders'),
        ('accounts','帳面',302,show_ledger,'set_country_flag = kgi_view_accounts')]:
    tip = tr('kgi_tab_'+tab+'_tt', label+'を表示する。')
    panel_widgets.append(panel_button('kgi_tab_'+tab,label,tip,finished,
        'hidden_trigger = { NOT = { AND = { '+selected+' } } }',
        'hidden_effect = { '+clear_page+action+' }',x,107,'GFX_standard_button_105'))

page_filter = 'OR = { '+before_final+' AND = { '+show_reforms+' } }'
panel_text('kgi_panel_reform_heading','§Y幕府改革§!',29,115,104,font='vic_22',visible=before_final)
has_voters = 'check_variable = { which = kgi_houses value = 1 }'
unfinished = f'NOT = {{ check_variable = {{ which = kgi_reforms value = {len(reforms)} }} }}'
panel_text('kgi_panel_votes','国内大名の賛成　[1020.Owner.kgi_votes.GetValue] / [1020.Owner.kgi_houses.GetValue] 家（過半数で可決）',
           137,118,272,align='right',visible=f'1020 = {{ {unfinished} owner = {{ {has_voters} }} }}')
panel_text('kgi_panel_no_voters','国内大名なし・採決不要',137,118,272,align='right',
           visible=f'1020 = {{ {unfinished} owner = {{ NOT = {{ {has_voters} }} }} }}')
for stage, reform in enumerate(reforms, 1):
    y = 149 + (stage-1)*36
    stage_value = f'check_variable = {{ which = kgi_reforms value = {stage} }}'
    previous = f'is_variable_equal = {{ which = kgi_reforms value = {stage-1} }}'
    override_row = f'1020 = {{ {previous} owner = {{ kgi_reform_needs_override = yes }} }}'
    key = f'kgi_panel_stage_{stage}'
    panel_text(key+'_title',reform.title,29,y,115,font='vic_22')
    panel_text(key+'_cost',f'普請 {reform.projects} 件　権威 {reform.authority}',150,y+3,145,
               visible=f'NOT = {{ {override_row} }}')
    panel_text(key+'_override_cost',f'普請 {reform.projects} 件　権威 {override_authority}',150,y+3,145,
               visible=override_row)
    completed = f'1020 = {{ {stage_value} }}'
    panel_text(key+'_done','§G施行済§!',300,y+3,110,align='centre',visible=completed)
    # EU4 1.37 logs a missing button every frame when a scripted text box receives hover.
    # Four vanilla 100 x 24 ledger controls cover one completed row without enabling a click.
    effect_tip = tr(key+'_effect_tt', f'§Y{reform.title}§!\\n{reform.benefit}')
    for x in (19, 119, 219, 319):
        panel_widgets.append(panel_button(key+f'_hover_{x}', '', effect_tip, completed,
                             'hidden_trigger = { always = no }', '', x, y-2, 'GFX_ledger_invisible_button'))
    if stage>1:
        panel_text(key+'_locked','未解禁',300,y+3,110,align='centre',
                   visible=f'1020 = {{ NOT = {{ check_variable = {{ which = kgi_reforms value = {stage-1} }} }} }}')
    panel_text(key+'_pending','将軍が施行',300,y+3,110,align='centre',
               visible=f'NOT = {{ kgi_court = yes }} 1020 = {{ {previous} }}')
    action_key = f'kgi_reform_{stage}'
    potential, allow, _ = panel_actions[action_key]
    for mode, suffix, caption in [('no', '_gui', '施行する'), ('yes', '_override_gui', '断行する')]:
        threshold = override_authority if mode == 'yes' else reform.authority
        progress = tr(action_key+suffix+'_requirements_tt',
                      f'完了した普請 [1020.kgi_projects.GetValue] / {reform.projects} 件　権威 [1020.kgi_authority.GetValue] / {threshold}')
        # Show the actual requirements instead of EU4's automatic breakdown of the vote recount.
        panel_widgets.append(panel_button(action_key+suffix, caption, action_key+'_desc',
                             potential+' kgi_reform_needs_override = '+mode,
                             f'custom_trigger_tooltip = {{ tooltip = {progress} {allow} }}',
                             f'hidden_effect = {{ kgi_enact_reform_{stage} = {{ OVERRIDE = {mode} }} }}',
                             303, y-3, 'GFX_standard_button_105'))

panel_text('kgi_panel_vote_rule',f'施行・断行ともに権威{reform_cost}を消費。断行は反対家の独立欲求＋{opposition_penalty}。',29,291,380,visible=before_final)
panel_text('kgi_policy_unset','§Y御触書§!　五年間の方針を選べます。',29,291,380,
           visible=finished+' 1020 = { kgi_term_live = no }')
for order in orders:
    panel_text('kgi_policy_brief_'+order.code,'発令中　§Y'+order.title+'§!',29,291,165,
               visible=finished+' 1020 = { kgi_term_live = yes has_province_flag = kgi_order_'+order.code+' }')
panel_text('kgi_policy_ready','§G特別措置の条件を達成§!',185,291,220,align='right',
           visible=finished+' 1020 = { kgi_special_open = yes has_province_flag = kgi_special_ready }')
panel_text('kgi_panel_works_heading','§Y普請と政務§!',29,327,139,font='vic_22')
panel_text('kgi_panel_due','評定の開催期',171,330,238,align='right',visible='kgi_council_due = yes')
panel_text('kgi_panel_wait','次の評定は着工から五年後',171,330,238,align='right',visible='NOT = { kgi_council_due = yes }')
panel_control('kgi_convene','五年の評定を開く',31,361,close=True)
panel_control('kgi_volunteer','普請奉行に志願する',31,361)
# Once all reforms have passed, both routes to the accounts open the same tab.
reform_page = page_filter
page_filter = before_final
panel_control('kgi_accounts','公儀の帳面を開く',255,361,close=True)
page_filter = finished+' '+show_reforms
panel_widgets.append(panel_button('kgi_open_ledger','公儀の帳面を開く','kgi_tab_accounts_tt',
    'always = yes','always = yes','hidden_effect = { '+clear_page+' set_country_flag = kgi_view_accounts }',
    255,361,'GFX_button_straight_152_32'))
page_filter = reform_page
panel_control('kgi_open_stores','備蓄蔵を開く',31,402)

page_filter = finished+' '+show_orders
exec(compile((source_dir/'order_panel.py').read_text(), 'order_panel.py', 'exec'))
page_filter = ''

# The country view ends at x=551. Leave the outliner, minimap and institution
# row accessible even at EU4's minimum logical HUD size of 1280 x 720.
panel = '''windowType = {
    name = "kgi_panel_window" scripted = yes position = { x = 558 y = 150 }
    size = { x = 438 y = 465 } orientation = "UPPER_LEFT" moveable = 0 fullScreen = no
    '''+'\n'.join(panel_widgets)+'\n}'
# EU4 discovers custom widgets as descendants of a supported vanilla window.
topbar_path = 'interface/topbar.gui'
topbar = (base/topbar_path).read_text(encoding='cp1252')
anchor = '} ### end of "topbar"'
assert topbar.count(anchor) == 1, 'Unrecognised EU4 topbar layout'
topbar = topbar.replace(anchor, '\n'.join(launchers)+'\n'+panel+'\n\t'+anchor)
write(topbar_path, '\n'.join(line.rstrip() for line in topbar.splitlines()))
write('common/custom_gui/kgi_panel.txt', '\n\n'.join(gui_definitions))
