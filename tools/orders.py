"""Five-year shogunal orders. Kyoto owns the term, the shogun receives its benefits."""
from typing import NamedTuple

term_days = 1825
order_cost = 10
special_threshold = 60
special_cost = 10

class Order(NamedTuple):
    code: str
    title: str
    short: str
    benefit: str
    modifier: str
    goal: str
    requirement: str
    reward: str
    effect: str

# Area measures can assist fellow daimyo, but never a foreign power across the border.
court_area = '''limit = { owner = { OR = { tag = ROOT kgi_daimyo_of = { LORD = ROOT } } } }'''
orders = [
    Order('farms', '勧農令', '開発コスト－5%', '開発コスト－5%', 'development_cost = -0.05',
          'store', '新田未開発の州で備蓄蔵を完成', '新田開発で基礎生産＋1（一州一度）',
          'event_target:kgi_order_site = { set_province_flag = kgi_reclaimed add_base_production = 1 }'),
    Order('shipping', '廻船奨励令', '交易効率・船舶交易力', '交易効率＋5%、船舶交易力＋15%',
          'trade_efficiency = 0.05 global_ship_trade_power = 0.15',
          'port', '港を完成', '御用港の州交易力＋50%（15年）',
          '''event_target:kgi_order_site = {
              remove_province_modifier = kgi_order_harbour
              add_province_modifier = { name = kgi_order_harbour duration = 5475 }
          }'''),
    Order('thrift', '倹約令', '顧問費・建設費－10%', '顧問コスト－10%、建設コスト－10%',
          'advisor_cost = -0.10 build_cost = -0.10',
          'road', '街道を完成', '同じエリアの建設コスト－15%（10年）',
          '''event_target:kgi_order_site = { area = { '''+court_area+'''
              remove_province_modifier = kgi_order_build
              add_province_modifier = { name = kgi_order_build duration = 3650 }
          } }'''),
    Order('army', '軍備増強令', '人的資源回復＋15%', '人的資源回復速度＋15%', 'manpower_recovery_speed = 0.15',
          'expedition', '海外遠征の公約を達成', '戦争疲弊度－2、人的資源3か月分を回復',
          'add_war_exhaustion = -2 add_yearly_manpower = 0.25'),
    Order('fleet', '海防令', '海軍士気・造船期間', '海軍士気＋10%、造船期間－15%',
          'naval_morale = 0.10 global_ship_recruit_speed = -0.15',
          'defence', '対外防衛戦に成功（白紙和平を含む）', '海軍伝統＋10', 'add_navy_tradition = 10'),
    Order('relief', '撫民令', '全国不穏度－2', '全国不穏度－2', 'global_unrest = -2',
          'store', '備蓄蔵を完成', '同じエリアの荒廃度－20',
          'event_target:kgi_order_site = { area = { '+court_area+' add_devastation = -20 } }'),
    Order('lords', '諸侯統制令', '独立欲求・外交評判', '属国の独立欲求－10%、外交評判＋1',
          'reduced_liberty_desire = 10 diplomatic_reputation = 1',
          'daimyo', '直属大名が奉行として普請を完成', '奉行家の独立欲求－15%（10年）',
          '''event_target:kgi_order_host = {
              remove_country_modifier = kgi_order_favour
              add_country_modifier = { name = kgi_order_favour duration = 3650 }
          }'''),
]
ranks = [
    ('peace', 80, '天下泰平', '年間正統性＋1、全国不穏度－1', 'legitimacy = 1 global_unrest = -1'),
    ('strong', 60, '威令貫徹', '年間正統性＋0.5', 'legitimacy = 0.5'),
    ('normal', 30, '通常', '補正なし', ''),
    ('weak', 10, '威信失墜', '全国不穏度＋1', 'global_unrest = 1'),
    ('crisis', 0, '公儀動揺', '全国不穏度＋2、外交評判－1', 'global_unrest = 2 diplomatic_reputation = -1'),
]
order_modifiers = []
def register_bonus(key, title, description, body):
    tr(key, title)
    tr('desc_'+key, description)
    order_modifiers.append(f'{key} = {{ {body} }}')

register_bonus('kgi_order_harbour','公儀の御用港','廻船奨励令により、幕府の物資を扱う港に指定された。','province_trade_power_modifier = 0.50')
register_bonus('kgi_order_build','公儀の資材調達','街道を通じて周辺の普請にも資材を供給している。','local_build_cost = -0.15')
register_bonus('kgi_order_favour','普請奉行への恩典','奉行としての功績を将軍が認め、当家を厚く遇した。','liberty_desire = -15')

order_triggers = [f'''
# Province scope, Kyoto. The start date is authoritative even on expiry day.
kgi_term_live = {{
    has_province_flag = kgi_order_date
    NOT = {{ had_province_flag = {{ flag = kgi_order_date days = {term_days} }} }}
}}
kgi_term_available = {{
    has_global_flag = kgi_edict
    check_variable = {{ which = kgi_reforms value = 4 }}
}}
kgi_may_issue = {{
    kgi_court = yes
    1020 = {{
        kgi_term_available = yes
        kgi_term_live = no
        check_variable = {{ which = kgi_authority value = {order_cost} }}
    }}
}}
kgi_special_open = {{
    kgi_term_available = yes
    kgi_term_live = yes
    has_province_flag = kgi_special_authorized
    NOT = {{ has_province_flag = kgi_special_used }}
}}
# Country scope. PREV inside the host is the actual shogun, even when a daimyo views the panel.
kgi_held_worksite = {{
    has_saved_global_event_target = kgi_order_site
    has_saved_global_event_target = kgi_order_host
    event_target:kgi_order_site = {{ owned_by = event_target:kgi_order_host }}
    event_target:kgi_order_host = {{ OR = {{ tag = PREV kgi_daimyo_of = {{ LORD = PREV }} }} }}
}}
''']
order_effects = []

def remove_bonus(name):
    return f'if = {{ limit = {{ has_country_modifier = {name} }} remove_country_modifier = {name} }}'

def ensure_bonus(name, duration=-1, *, hidden=False):
    visibility = ' hidden = yes' if hidden else ''
    return f'''if = {{
        limit = {{ NOT = {{ has_country_modifier = {name} }} }}
        add_country_modifier = {{ name = {name} duration = {duration}{visibility} }}
    }}'''

# Reconcile only on a change of band or a missing modifier. Normal has no modifier.
rank_updates = []
clear_ranks = []
upper = 101
for code, lower, title, benefit, modifier in ranks:
    key = 'kgi_rank_'+code
    band = f'{lower}～{upper-1}'
    tr(key+'_tt',f'権威{band}　{title}。{benefit}。')
    bounds = f'check_variable = {{ which = kgi_authority value = {lower} }}'
    if upper <= 100:
        bounds += f' NOT = {{ check_variable = {{ which = kgi_authority value = {upper} }} }}'
    order_triggers.append(f'{key}_active = {{ {bounds} }}')
    if modifier:
        register_bonus(key, title, '公儀の権威が'+band+'の間、幕府に適用される。', modifier)
        clear_ranks.append(remove_bonus(key))
        rank_updates.append(f'''if = {{ limit = {{ 1020 = {{ {key}_active = yes }} }} {ensure_bonus(key)} }}
            else_if = {{ limit = {{ has_country_modifier = {key} }} remove_country_modifier = {key} }}''')
    upper = lower
order_effects.append('''kgi_sync_rank = {
    if = { limit = { NOT = { has_country_flag = kgi_rank_admin } } set_country_flag = kgi_rank_admin }
    '''+' '.join(rank_updates)+' }')

clear_policies = []
clear_flags = []
restore = []
goals = {k:[] for k in ('store','road','port','expedition','defence')}
ai_specials = []
for order in orders:
    code = order.code
    name = 'kgi_order_'+code
    register_bonus(name,order.title,f'特別措置の条件　{order.requirement}。発令時に権威{special_threshold}以上が必要。',order.modifier)
    clear_policies.append(remove_bonus(name))
    clear_flags.append('clr_province_flag = '+name)
    # A successor only inherits the remainder. Hide the engine's new five-year
    # end date here. The panel and Kyoto's expiry event keep the original date.
    restore.append(f'if = {{ limit = {{ 1020 = {{ has_province_flag = {name} }} }} {ensure_bonus(name, term_days, hidden=True)} }}')
    # Capture eligibility before paying. A subsequent rise above 60 cannot qualify a weak order.
    order_effects.append(f'''kgi_issue_{code} = {{
        if = {{
            limit = {{ kgi_may_issue = yes }}
            1020 = {{
                kgi_close_term = yes
                if = {{ limit = {{ check_variable = {{ which = kgi_authority value = {special_threshold} }} }}
                    set_province_flag = kgi_special_authorized
                }}
                set_province_flag = kgi_order_date
                set_province_flag = {name}
                kgi_change_authority = {{ AMOUNT = -{order_cost} }}
                province_event = {{ id = kogi.90 days = {term_days} }}
            }}
            add_country_modifier = {{ name = {name} duration = {term_days} }}
        }}
    }}''')
    # The inspection and the GUI click are separate. Keep their targets across event chains and saves.
    gate = 'kgi_waiting_'+code+' = yes'
    target = ''
    recheck = ''
    if order.goal in ('store','port','road','daimyo'):
        gate += ''' event_target:kgi_worksite = { owned_by = event_target:kgi_host }
                    event_target:kgi_host = { OR = { tag = ROOT kgi_daimyo_of = { LORD = ROOT } } }'''
        target = '''event_target:kgi_host = { save_global_event_target_as = kgi_order_host }
                    event_target:kgi_worksite = { save_global_event_target_as = kgi_order_site }'''
        recheck = 'kgi_held_worksite = yes'
        if code == 'farms':
            gate += ' event_target:kgi_worksite = { NOT = { has_province_flag = kgi_reclaimed } }'
            recheck += ' event_target:kgi_order_site = { NOT = { has_province_flag = kgi_reclaimed } }'
        if code == 'lords':
            gate += ' event_target:kgi_host = { kgi_daimyo_of = { LORD = ROOT } }'
            recheck = 'has_saved_global_event_target = kgi_order_host event_target:kgi_order_host = { kgi_daimyo_of = { LORD = PREV } }'
    order_triggers.append(f'''kgi_waiting_{code} = {{
        kgi_court = yes
        1020 = {{ kgi_special_open = yes has_province_flag = {name} NOT = {{ has_province_flag = kgi_special_ready }} }}
    }}
    kgi_can_reward_{code} = {{
        kgi_court = yes
        1020 = {{
            kgi_special_open = yes
            has_province_flag = {name}
            has_province_flag = kgi_special_ready
            check_variable = {{ which = kgi_authority value = {special_cost} }}
        }}
        {recheck}
    }}''')
    for goal in (('store','road','port') if order.goal == 'daimyo' else (order.goal,)):
        goals[goal].append(f'''if = {{ limit = {{ {gate} }} {target}
            1020 = {{ set_province_flag = kgi_special_ready }}
        }}''')
    order_effects.append(f'''kgi_reward_{code} = {{
        if = {{
            limit = {{ kgi_can_reward_{code} = yes }}
            1020 = {{
                set_province_flag = kgi_special_used
                clr_province_flag = kgi_special_ready
                kgi_change_authority = {{ AMOUNT = -{special_cost} }}
            }}
            {order.effect}
        }}
    }}''')
    ai_specials.append(f'if = {{ limit = {{ kgi_can_reward_{code} = yes }} kgi_reward_{code} = yes }}')

for goal, reports in goals.items():
    order_effects.append('kgi_complete_'+goal+' = { '+' '.join(reports)+' }')
order_effects.append('''
kgi_clear_orders = { '''+' '.join(clear_policies)+''' }
kgi_clear_government = {
    clr_country_flag = kgi_rank_admin
    clr_country_flag = kgi_view_orders
    clr_country_flag = kgi_view_accounts
    kgi_clear_orders = yes
    '''+' '.join(clear_ranks)+'''
}
# Province scope, Kyoto. Do not clear permanent reclamation marks or completed works.
kgi_close_term = {
    if = { limit = { has_province_flag = kgi_order_date } owner = { kgi_clear_orders = yes } }
    clr_province_flag = kgi_order_date
    clr_province_flag = kgi_special_authorized
    clr_province_flag = kgi_special_ready
    clr_province_flag = kgi_special_used
    '''+' '.join(clear_flags)+'''
    if = { limit = { has_saved_global_event_target = kgi_order_host } clear_global_event_target = kgi_order_host }
    if = { limit = { has_saved_global_event_target = kgi_order_site } clear_global_event_target = kgi_order_site }
}
kgi_sync_term = {
    1020 = {
        if = { limit = { NOT = { has_province_flag = kgi_accounts_started } } kgi_open_year = yes }
        if = { limit = { has_province_flag = kgi_order_date OR = { kgi_term_live = no kgi_term_available = no } }
            kgi_close_term = yes
        }
    }
    if = { limit = { 1020 = { kgi_term_live = yes } }
        '''+' '.join(restore)+'''
    }
}
kgi_ai_order = {
    if = { limit = { 1020 = { check_variable = { which = kgi_authority value = 40 } has_province_flag = kgi_special_ready } }
        '''+' '.join(ai_specials)+'''
    }
    if = { limit = { kgi_may_issue = yes 1020 = { check_variable = { which = kgi_authority value = 60 } } }
        if = { limit = { any_war_enemy_country = { has_country_flag = kgi_defend } } kgi_issue_fleet = yes }
        else_if = { limit = { is_at_war = yes } kgi_issue_army = yes }
        else_if = { limit = { any_subject_country = { is_subject_of_type = daimyo_vassal liberty_desire = 40 } } kgi_issue_lords = yes }
        else = { random_list = {
            30 = { kgi_issue_farms = yes }
            25 = { kgi_issue_thrift = yes }
            25 = { kgi_issue_shipping = yes }
            20 = { kgi_issue_relief = yes }
        } }
    }
}''')
# A province event follows Kyoto, so a change of shogun cannot refresh the term.
event(90,'御触書の満了','五年の任期が満了した。',[],province=True,hidden=True,
      trigger=f'province_id = 1020 had_province_flag = {{ flag = kgi_order_date days = {term_days} }}',
      immediate='kgi_close_term = yes')
write('common/event_modifiers/kgi_orders.txt','\n'.join(order_modifiers))
write('common/scripted_triggers/kgi_orders.txt','\n'.join(order_triggers))
write('common/scripted_effects/kgi_orders.txt','\n'.join(order_effects))
