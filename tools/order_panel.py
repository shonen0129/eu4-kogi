"""The post-reform sheets share the existing court window and its navigation."""
orders_page = page_filter
no_order = '1020 = { kgi_term_live = no }'
live = '1020 = { kgi_term_live = yes }'
special_open = '1020 = { kgi_special_open = yes }'
achieved = '1020 = { has_province_flag = kgi_special_ready }'
lord_only = 'custom_trigger_tooltip = { tooltip = kgi_shogun_only_tt kgi_court = yes }'
tr('kgi_shogun_only_tt','将軍だけが選択できます。')
tr('kgi_issue_cost_tt',f'公儀の権威が{order_cost}以上ある。')
tr('kgi_special_cost_tt',f'公儀の権威が{special_cost}以上あり、対象が現在も有効である。')

def order_button(name, caption, tooltip, allow, effect, x, y, visible='always = yes'):
    panel_widgets.append(panel_button(name, caption, tr(name+'_tt',tooltip), visible,
        lord_only+' '+allow, 'hidden_effect = { '+effect+' = yes }', x, y, 'GFX_standard_button_105'))

page_filter = orders_page+' '+no_order
for index, order in enumerate(orders):
    row = 'kgi_choose_'+order.code
    y = 150 + 35*index
    panel_text(row+'_title',order.title,28,y+2,108,font='vic_22')
    panel_text(row+'_brief',order.short,139,y+5,160)
    scope_note = '（幕府・直属大名領のみ）' if order.code in ('thrift','relief') else ''
    tip = (f'§Y{order.title}§!　権威{order_cost}を消費し、5年間発令。\\n{order.benefit}。\\n'
           f'§Y特別措置§!　発令時に権威{special_threshold}以上で、任期中に一度。\\n'
           f'条件　{order.requirement}。追加の権威{special_cost}で実施可能。\\n{order.reward}{scope_note}。')
    order_button(row, '発令する', tip,
                 'custom_trigger_tooltip = { tooltip = kgi_issue_cost_tt kgi_may_issue = yes }',
                 'kgi_issue_'+order.code, 303, y-2)
panel_text('kgi_choose_cost',f'発令に権威{order_cost}を消費。任期は5年、同時に一つまで。',28,399,390)
panel_text('kgi_choose_high',f'§G発令時の権威{special_threshold}以上。特別措置の対象です。§!',28,425,390,
           visible=f'1020 = {{ check_variable = {{ which = kgi_authority value = {special_threshold} }} }}')
panel_text('kgi_choose_low',f'特別措置には発令時に権威{special_threshold}以上が必要です。',28,425,390,
           visible=f'1020 = {{ NOT = {{ check_variable = {{ which = kgi_authority value = {special_threshold} }} }} }}')

page_filter = orders_page+' '+live
panel_text('kgi_active_heading','§Y発令中の御触書§!',28,151,170)
for year in range(5):
    lower = f'had_province_flag = {{ flag = kgi_order_date days = {year*365} }}' if year else ''
    upper = f'NOT = {{ had_province_flag = {{ flag = kgi_order_date days = {(year+1)*365} }} }}'
    panel_text(f'kgi_term_year_{year+1}', f'{year+1}年目　残り{5-year}年以内',196,151,210,align='right',
               visible='1020 = { '+lower+' '+upper+' }')
panel_text('kgi_special_heading',f'§Y特別措置§!　権威{special_cost}・任期中に一度',28,244,390,font='vic_22')
for order in orders:
    row = 'kgi_active_'+order.code
    active = '1020 = { has_province_flag = kgi_order_'+order.code+' }'
    panel_text(row+'_title',order.title,28,178,380,font='vic_29',visible=active)
    panel_text(row+'_benefit',order.benefit,28,212,390,visible=active)
    panel_text(row+'_goal','条件　'+order.requirement,28,278,390,visible=active)
    panel_text(row+'_reward','効果　'+order.reward,28,302,390,visible=active)
    if order.goal in ('store','road','port'):
        panel_text(row+'_target','対象州　[kgi_order_site.GetName]',28,329,390,
                   visible=active+' '+achieved+' has_saved_global_event_target = kgi_order_site')
    if order.goal == 'daimyo':
        panel_text(row+'_target','奉行家　[kgi_order_host.GetName]',28,329,390,
                   visible=active+' '+achieved+' has_saved_global_event_target = kgi_order_host')
    if order.code in ('thrift','relief'):
        panel_text(row+'_area','効果は幕府と直属大名の領内に限ります。',28,355,390,visible=active)
    available = 'kgi_can_reward_'+order.code+' = yes'
    order_button(row+'_special','実施する',order.reward+f'。公儀の権威を{special_cost}消費する。',
                 'custom_trigger_tooltip = { tooltip = kgi_special_cost_tt '+available+' }',
                 'kgi_reward_'+order.code,303,395,visible=active+' '+achieved+' '+special_open)
panel_text('kgi_special_weak',f'発令時の権威が{special_threshold}未満のため、今期の特別措置はありません。',28,396,390,
           visible='1020 = { NOT = { has_province_flag = kgi_special_authorized } }')
panel_text('kgi_special_wait','条件の達成を待っています。',28,398,380,
           visible=special_open+' NOT = { '+achieved+' }')
panel_text('kgi_special_done','§G今期の特別措置は実施済みです。§!',28,398,380,
           visible='1020 = { has_province_flag = kgi_special_used }')
panel_text('kgi_special_go','§G条件達成§!　将軍が実施できます。',28,399,270,
           visible=special_open+' '+achieved+' 1020 = { owner = { OR = { '+
                   ' '.join('kgi_can_reward_'+o.code+' = yes' for o in orders)+' } } }')
panel_text('kgi_special_invalid','権威不足または対象が無効です。',28,399,270,
           visible=special_open+' '+achieved+' 1020 = { owner = { NOT = { OR = { '+
                   ' '.join('kgi_can_reward_'+o.code+' = yes' for o in orders)+' } } } }')

page_filter = finished+' '+show_ledger
panel_text('kgi_ledger_heading','§Y公儀の権威§!',28,148,160,font='vic_22')
panel_text('kgi_ledger_net','年次集計後の増減　[1020.kgi_year_delta.GetValue]',183,151,223,align='right')
upper = 101
for i,(code,lower,title,benefit,modifier) in enumerate(ranks):
    y = 183+i*28
    prefix = 'kgi_ledger_'+code
    panel_text(prefix+'_band',f'{lower}～{upper-1}',28,y,76)
    for current in (True,False):
        state = 'yes' if current else 'no'
        panel_text(prefix+'_'+state, '§Y'+title+'§!' if current else title,110,y,82,
                   visible='1020 = { kgi_rank_'+code+'_active = '+state+' }')
    panel_text(prefix+'_effects',benefit,204,y,205)
    upper = lower
panel_text('kgi_record_heading','§Y直近の戦役§!',28,333,135,font='vic_22')
panel_text('kgi_no_record','記録なし',164,336,243,align='right',
           visible='1020 = { NOT = { check_variable = { which = kgi_last_war value = 1 } } }')
for result, label in war_records.items():
    panel_text('kgi_record_'+str(result),label,164,336,243,align='right',
               visible=f'1020 = {{ is_variable_equal = {{ which = kgi_last_war value = {result} }} }}')
panel_text('kgi_ledger_rules','平穏な年は権威＋2。将軍の代替わりは権威－5。',28,376,390)
panel_text('kgi_ledger_special',f'権威{special_threshold}以上で御触書を発令すると特別措置が可能。',28,407,390)
