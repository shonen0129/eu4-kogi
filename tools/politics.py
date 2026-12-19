from typing import NamedTuple

write('common/event_modifiers/kgi_court.txt','''
kgi_port = { province_trade_power_modifier = 0.35 }
kgi_road = { local_friendly_movement_speed = 0.20 supply_limit_modifier = 0.20 }
kgi_store = { local_unrest = -2 local_manpower_modifier = 0.15 }
kgi_defiance = { diplomatic_reputation = -1 }
kgi_honoured = { diplomatic_reputation = 1 }
kgi_survey = { local_tax_modifier = 0.10 local_unrest = -1 }
kgi_assurance = { liberty_desire = -5 }
kgi_service = { land_forcelimit_modifier = 0.05 }
kgi_laws = { stability_cost_modifier = -0.10 }
kgi_compact = { diplomatic_reputation = 1 vassal_income = 0.10 governing_capacity_modifier = 0.10 }
''')
tr('kgi_survey','幕府の検地')
tr('desc_kgi_survey','幕府が田畑の広さと石高を調べ、年貢の納め先を定めた。幕府直轄の中核州である間、検地の効果を受ける。')
tr('kgi_assurance','所領安堵')
tr('desc_kgi_assurance','将軍が諸家の所領を公に認めたことで、幕府への信頼が高まっている。')
for key,name in {'port':'公儀の指定港','road':'街道と宿駅','store':'公儀の備蓄蔵','defiance':'公儀への不服従','honoured':'公儀への奉公','service':'軍役帳','laws':'武家諸法度','compact':'幕藩体制'}.items(): tr('kgi_'+key,name)
for key,desc in {
    'port':'公儀の普請で港と航路が整い、商船の往来が増えている。',
    'road':'街道と宿駅が整い、軍勢の移動と兵糧の調達が容易になった。',
    'store':'備蓄した米で領内の暮らしを支えている。荒廃度が5以上なら、蔵を開いて復旧に充てられる。',
    'defiance':'将軍の裁定または停戦命令を拒んだため、公儀の信頼を失っている。',
    'honoured':'公儀の普請を成し遂げ、将軍から恩賞を受けた。',
    'service':'諸家が負担する軍役を定め、幕府が動員できる兵を増やした。',
    'laws':'武家の守るべき法を定め、幕府の統治が安定した。将軍の代替わりで失う公儀の権威が10から5に減る。',
    'compact':'幕府の行政機構が整い、より広い領土を治められる。将軍の外交上の信用と属国からの収入も増している。',
    'settlement':'この州の境目争いはすでに評定に持ち込まれた。記録が残る間は再び提訴できない。',
    'petition_timer':'先の訴えから二年がたつまで、新たな境目争いを提訴できない。',
}.items():
    tr('desc_kgi_'+key,desc)
write('common/opinion_modifiers/kgi_opinion.txt','''
kgi_favour = { opinion = 20 yearly_decay = 2 }
kgi_resent = { opinion = -25 yearly_decay = 2 }
kgi_favouritism = { opinion = -10 yearly_decay = 2 }
''')
tr('kgi_favour','公儀による恩顧')
tr('kgi_resent','公儀への不満')
tr('kgi_favouritism','普請奉行の偏り')
tr('kgi_nominee_tt','この家は次の普請奉行に指名されていない。')
tr('kgi_can_volunteer_tt','この家はまだ普請奉行に志願していない。')
tr('kgi_council_due_tt','初めての評定か、前回の着工から5年以上が経過している。')
action('kgi_appoint','次の普請奉行に指名する','次の評定の事業をこの家に委ねる。評定前に指名し直せる。','kgi_court = yes FROM = { is_subject_of_type = daimyo_vassal is_subject_of = ROOT }','custom_trigger_tooltip = { tooltip = kgi_nominee_tt FROM = { NOT = { has_country_flag = kgi_nominee } } }','hidden_effect = { every_subject_country = { clr_country_flag = kgi_nominee } FROM = { set_country_flag = kgi_nominee } }')
panel_action('kgi_volunteer','公儀の普請を願い出る','将軍に次の事業への参加を願い出る。将軍の指名がないときは志願した家が優先される。','is_subject_of_type = daimyo_vassal overlord = { kgi_court = yes }','custom_trigger_tooltip = { tooltip = kgi_can_volunteer_tt NOT = { has_country_flag = kgi_volunteer_flag } }','hidden_effect = { set_country_flag = kgi_volunteer_flag }','1')
tr('kgi_council_funds_tt','幕府の資金が30ダカット以上、または直属大名がいて幕府の資金が15ダカット以上。')
choose_house = 'kgi_choose_works_daimyo = yes country_event = { id = kogi.82 }'
choose_retainer = 'save_event_target_as = kgi_host country_event = { id = kogi.82 }'
panel_action('kgi_convene','五年の評定を開く',
    '直属大名を奉行に指名し、その家の日本または海外の所領を整備できる。幕府の海外直轄領には直臣を派遣でき、国内大名が0家なら日本の直轄領も選べる。着手金は幕府が30ダカット、または大名と各15ダカット。二年後の恩賞は10ダカット。',
    'kgi_court = yes',
    """custom_trigger_tooltip = { tooltip = kgi_council_due_tt kgi_council_due = yes }
       custom_trigger_tooltip = { tooltip = kgi_council_funds_tt
           OR = { treasury = 30 AND = { treasury = 15 any_subject_country = { is_subject_of_type = daimyo_vassal } } }
       }""",
    """if = { limit = { any_subject_country = { is_subject_of_type = daimyo_vassal } }
           if = { limit = { kgi_can_appoint_retainer = yes } country_event = { id = kogi.81 } }
           else = { """+choose_house+""" }
       }
       else = { """+choose_retainer+""" }""",'1',True)
write('common/scripted_effects/kgi_works.txt', """
kgi_choose_works_daimyo = {
    if = { limit = { any_subject_country = { is_subject_of_type = daimyo_vassal has_country_flag = kgi_nominee } }
        random_subject_country = { limit = { is_subject_of_type = daimyo_vassal has_country_flag = kgi_nominee } save_event_target_as = kgi_host } }
    else_if = { limit = { any_subject_country = { is_subject_of_type = daimyo_vassal has_country_flag = kgi_volunteer_flag } }
        random_subject_country = { limit = { is_subject_of_type = daimyo_vassal has_country_flag = kgi_volunteer_flag } save_event_target_as = kgi_host } }
    else = { random_subject_country = { limit = { is_subject_of_type = daimyo_vassal } save_event_target_as = kgi_host } }
}
kgi_pick_worksites = {
    event_target:kgi_host = {
        if = { limit = { NOT = { tag = ROOT } capital_scope = { kgi_works_in_japan = $IN_JAPAN$ } }
            capital_scope = { save_event_target_as = kgi_site } }
        else = { random_owned_province = { limit = { kgi_works_in_japan = $IN_JAPAN$ } save_event_target_as = kgi_site } }
        # Prefer an undeveloped site for the once-per-province reclamation grant.
        if = {
            limit = {
                ROOT = { kgi_waiting_farms = yes }
                event_target:kgi_site = { has_province_flag = kgi_reclaimed }
            }
            random_owned_province = {
                limit = { kgi_works_in_japan = $IN_JAPAN$ NOT = { has_province_flag = kgi_reclaimed } }
                save_event_target_as = kgi_site
            }
        }
        # Bind both map labels, including for inland-only estates. Only a real port can be commissioned.
        event_target:kgi_site = { save_event_target_as = kgi_port_site }
        random_owned_province = { limit = { kgi_works_in_japan = $IN_JAPAN$ has_port = yes } save_event_target_as = kgi_port_site }
    }
}
""")
show_projects = """if = { limit = { event_target:kgi_host = { tag = ROOT } } country_event = { id = kogi.80 } }
    else = { country_event = { id = kogi.10 } }"""
event(81,'五年の評定 ― 奉行を選ぶ','直属大名にその家の所領を整備させるか、直臣を任じて幕府の直轄領を普請するかを選ぶ。',[
    ('直属大名に普請を委ねる。','any_subject_country = { is_subject_of_type = daimyo_vassal }',choose_house,2),
    ('直臣を任じて幕府の直轄領を整える。','kgi_can_appoint_retainer = yes',choose_retainer,1),
    ('今回は見送る。','','',0)],trigger='kgi_court = yes kgi_council_due = yes')
event(82,'五年の評定 ― 普請先を選ぶ','奉行が普請を行う地域を選ぶ。次の画面で候補の州と事業を確認できる。',[
    ('日本地方の所領で普請する。','kgi_works_home_available = yes','kgi_pick_worksites = { IN_JAPAN = yes } '+show_projects,1),
    ('海外の所領で普請する。','kgi_works_abroad_available = yes','kgi_pick_worksites = { IN_JAPAN = no } '+show_projects,1),
    ('今回は見送る。','','',0)],trigger='kgi_court = yes kgi_council_due = yes')
projects=[('port','港と航路を整える','event_target:kgi_port_site','交易力＋35%'),('store','蔵を設ける','event_target:kgi_site','不穏度－2・人的資源＋15%'),('road','街道と宿駅を整える','event_target:kgi_site','友軍の移動速度・補給限界＋20%')]
opts=[]
for index,(code,title,site,bonus) in enumerate(projects):
    cond = f'exists = {site} {site} = {{ owned_by = event_target:kgi_host }}'
    if code == 'port':
        cond += f' {site} = {{ has_port = yes }}'
    opts.append((f'[{site.removeprefix("event_target:")}.GetName]で{title}（{bonus}）',cond,site+' = { save_event_target_as = kgi_worksite } country_event = { id = kogi.'+str(11+index)+' }',1))
opts.append(('今回は見送る。','','',0))
event(10,'五年の評定','普請奉行の候補は[kgi_host.GetName]。候補地と事業を選んで着手金を決める。',opts,trigger='kgi_court = yes')
tr('kgi_work_complete_tt','完了した普請が§G1件§!増える。')
count_work = described_effect('kgi_work_complete_tt', '1020 = { change_variable = { which = kgi_projects value = 1 } }')
retainer_options = []
for index,(code,title,site,bonus) in enumerate(projects):
    schedule = f'''1020 = {{ clr_province_flag = kgi_council_date set_province_flag = kgi_council_date }}
        country_event = {{ id = kogi.{14+index} days = 730 }}'''
    can_commission = f'kgi_can_appoint_retainer = yes exists = {site} {site} = {{ kgi_retainer_worksite = yes }}'
    if code == 'port':
        can_commission += f' {site} = {{ has_port = yes }}'
    commission = f'''{site} = {{ save_event_target_as = kgi_worksite }}
        add_treasury = -30
        {schedule}'''
    retainer_options.append((
        f'[{site.removeprefix("event_target:")}.GetName]で{title}（{bonus}）', can_commission,
        f'if = {{ limit = {{ {can_commission} }} {commission} }}', 1))
    started='''if = { limit = { event_target:kgi_host = { has_country_flag = kgi_last_host } }
            every_subject_country = { limit = { is_subject_of_type = daimyo_vassal NOT = { tag = event_target:kgi_host } } add_opinion = { who = ROOT modifier = kgi_favouritism } } }
        every_subject_country = { clr_country_flag = kgi_last_host }
        event_target:kgi_host = {
            set_country_flag = kgi_last_host
            clr_country_flag = kgi_nominee clr_country_flag = kgi_volunteer_flag
        } '''+schedule
    conditions='kgi_court = yes kgi_council_due = yes event_target:kgi_host = { is_subject_of = ROOT is_subject_of_type = daimyo_vassal } event_target:kgi_worksite = { owned_by = event_target:kgi_host }'
    event(11+index,title,'[kgi_worksite.GetName]で着工する。幕府が全額を出せば奉行は恩を感じる。共同負担なら幕府の支出は減るが、奉行も金庫から支払う。',[
        ('公儀が30ダカットを出す。',conditions+' treasury = 30','add_treasury = -30 event_target:kgi_host = { add_opinion = { who = ROOT modifier = kgi_favour } } '+started,2),
        ('公儀と奉行が15ダカットずつ出す。',conditions+' treasury = 15 event_target:kgi_host = { treasury = 15 }','add_treasury = -15 event_target:kgi_host = { add_treasury = -15 } '+started,1),
        ('着工を延期する。','','',0)])
    # The commissioning shogun holds the worksite for a retainer. Older daimyo projects keep their original host.
    valid='kgi_court = yes event_target:kgi_host = { OR = { tag = ROOT is_subject_of = ROOT } } event_target:kgi_worksite = { owned_by = event_target:kgi_host }'
    complete='event_target:kgi_worksite = { add_province_modifier = { name = kgi_'+code+' duration = 5475 } } ' + count_work + ' '
    report = ' hidden_effect = { kgi_complete_'+code+' = yes }'
    event(14+index,'普請の検分','普請奉行から[kgi_worksite.GetName]の完成報告が届いた。恩賞に10ダカットを約束している。施設の効力は15年間続く。',[
        ('恩賞を支払う。権威＋4。',valid+' treasury = 10','add_treasury = -10 event_target:kgi_host = { if = { limit = { is_subject_of = ROOT } add_treasury = 10 add_country_modifier = { name = kgi_honoured duration = 1825 } } } '+complete+authority(4)+report,10),
        ('恩賞を反故にする。権威－5。',valid,complete+'event_target:kgi_host = { if = { limit = { is_subject_of = ROOT } add_opinion = { who = ROOT modifier = kgi_resent } } } '+authority(-5)+report,0),
        ('領主または幕府の交代により計画を清算する。','NOT = { AND = { '+valid+' } }','',1)])
retainer_options.append(('任命を見送る。','','',0))
event(80,'五年の評定 ― 直臣を普請奉行に任じる',
    '幕府の直臣に委ねる普請を選ぶ。任命と同時に幕府の蔵から着手金30ダカットを出す。二年後の検分で支払う恩賞は10ダカット。港は選んだ地域に直轄の港があるときに選べる。', retainer_options,
    trigger='kgi_can_appoint_retainer = yes')
panel_action('kgi_open_stores','備蓄蔵を開く','荒廃度5以上の自領にある公儀の蔵を開き、荒廃を10軽減する。備蓄を消費する。','OR = { kgi_court = yes AND = { is_subject_of_type = daimyo_vassal overlord = { kgi_court = yes } } } any_owned_province = { has_province_modifier = kgi_store }','any_owned_province = { has_province_modifier = kgi_store devastation = 5 }','random_owned_province = { limit = { has_province_modifier = kgi_store devastation = 5 } remove_province_modifier = kgi_store add_devastation = -10 }', '1')
# The council rows, AI decisions and enactment effects use the same reform definitions.
class Reform(NamedTuple):
    title: str
    decision: str
    projects: int
    authority: int
    benefit: str
    on_enact: str = ''
    modifier: str = ''

reforms = [
    Reform('検地と所領安堵', '検地を行い、諸家の所領を安堵する', 1, 55,
           '幕府の直轄中核州は州税収＋10%、州の不穏度－1。海外や施行後に中核化した州も対象。\\n'
           '国内外の直属大名は独立欲求－5%。\\n'
           '施行時に大名が持つ日本の所領を記録する。安堵した州を裁定で他家に引き渡すと権威－5。',
           on_enact='every_subject_country = { limit = { kgi_domestic = yes } every_owned_province = { limit = { region = japan_region } set_province_flag = kgi_title_@ROOT } }'),
    Reform('諸家の軍役', '諸家の軍役を定める', 2, 60,
           '幕府の陸軍扶養限界＋5%（軍役帳）。遠征の軍役を命じられた大名は15ダカットで金納できる。',
           modifier='kgi_service'),
    Reform('武家諸法度', '武家諸法度を公布する', 3, 65,
           '幕府の安定度コスト－10%。将軍の代替わりで失う公儀の権威が10から5に減る。\\n'
           '外交行動「法度違反を譴責する」を解禁。裁定や停戦命令を拒んだ直属大名の不服従を解き、過料10ダカットを徴収できる。',
           modifier='kgi_laws'),
    Reform('幕藩体制', '幕藩体制を確立する', 4, 70,
           '幕府の領土管理限界＋10%、外交評判＋1、属国収入＋10%。',
           modifier='kgi_compact'),
]
override_authority = 80
reform_cost = 10
opposition_penalty = 10
# Restore only missing standing bonuses. Land registration and enactment costs are one-off.
bonuses = []
remove_bonuses = []
for stage, reform in enumerate(reforms, 1):
    if reform.modifier:
        bonuses.append(f'''if = {{
            limit = {{
                1020 = {{ check_variable = {{ which = kgi_reforms value = {stage} }} }}
                NOT = {{ has_country_modifier = {reform.modifier} }}
            }}
            add_country_modifier = {{ name = {reform.modifier} duration = -1 }}
        }}''')
        remove_bonuses.append(f'if = {{ limit = {{ has_country_modifier = {reform.modifier} }} remove_country_modifier = {reform.modifier} }}')
reform_effects = ['''
# Province scope. The owner can change independently of the province's original title.
kgi_sync_survey = {
    if = {
        limit = { is_core = owner owner = { kgi_survey_active = yes } }
        if = {
            limit = { NOT = { has_province_modifier = kgi_survey } }
            add_province_modifier = { name = kgi_survey duration = -1 }
        }
    }
    else_if = {
        limit = { has_province_modifier = kgi_survey }
        remove_province_modifier = kgi_survey
    }
}
# Country scope. Give the subject a standing modifier so ordinary vassals are unaffected.
kgi_sync_assurance = {
    if = {
        limit = { is_subject_of_type = daimyo_vassal overlord = { kgi_survey_active = yes } }
        if = {
            limit = { NOT = { has_country_modifier = kgi_assurance } }
            add_country_modifier = { name = kgi_assurance duration = -1 }
        }
    }
    else_if = {
        limit = { has_country_modifier = kgi_assurance }
        remove_country_modifier = kgi_assurance
    }
}
# Only the current shogun's land and subjects need to be reconciled on load or refresh.
kgi_refresh_court = {
    if = {
        limit = { kgi_survey_active = yes }
        if = { limit = { NOT = { has_country_flag = kgi_survey_admin } } set_country_flag = kgi_survey_admin }
        every_owned_province = { kgi_sync_survey = yes }
        every_subject_country = { kgi_sync_assurance = yes }
    }
    if = {
        limit = { kgi_court = yes }
        ''' + '\n'.join(bonuses) + '''
        kgi_sync_rank = yes
        kgi_sync_term = yes
    }
    kgi_count_support = yes
}
# End the current administration without erasing titles or the reform level in Kyoto.
kgi_clear_court_bonuses = {
    kgi_clear_government = yes
    clr_country_flag = kgi_survey_admin
    every_owned_province = { limit = { has_province_modifier = kgi_survey } remove_province_modifier = kgi_survey }
    every_subject_country = { limit = { has_country_modifier = kgi_assurance } remove_country_modifier = kgi_assurance }
    ''' + '\n'.join(remove_bonuses) + '''
}
kgi_court_pulse = {
    if = {
        limit = { OR = {
            AND = { has_country_flag = kgi_survey_admin NOT = { kgi_survey_active = yes } }
            AND = { has_country_flag = kgi_rank_admin NOT = { kgi_court = yes } }
        } }
        kgi_clear_court_bonuses = yes
    }
    if = { limit = { kgi_shogun = yes } kgi_refresh_court = yes }
    # Scripted independence can bypass on_dependency_lost.
    if = { limit = { has_country_modifier = kgi_assurance } kgi_sync_assurance = yes }
    if = { limit = { has_country_modifier = kgi_order_favour NOT = { is_subject_of_type = daimyo_vassal overlord = { kgi_court = yes } } }
        remove_country_modifier = kgi_order_favour
    }
}''']
for stage, reform in enumerate(reforms, 1):
    key = f'kgi_reform_{stage}'
    previous = f'is_variable_equal = {{ which = kgi_reforms value = {stage-1} }}'
    potential = f'kgi_court = yes 1020 = {{ {previous} }}'
    allow = f'''1020 = {{
        check_variable = {{ which = kgi_projects value = {reform.projects} }}
        check_variable = {{ which = kgi_authority value = {reform.authority} }}
    }}
    OR = {{ kgi_reform_needs_override = no 1020 = {{ check_variable = {{ which = kgi_authority value = {override_authority} }} }} }}'''
    # Recount before committing; a normal click must never penalize opponents if the vote changed.
    enact = f'kgi_enact_reform_{stage}'
    reform_effects.append(f'''{enact} = {{
        kgi_count_support = yes
        if = {{
            limit = {{ {potential} {allow} kgi_reform_needs_override = $OVERRIDE$ }}
            if = {{ limit = {{ kgi_reform_needs_override = yes }}
                every_subject_country = {{
                    limit = {{ kgi_domestic = yes NOT = {{ kgi_votes_for_reform = {{ LORD = PREV }} }} }}
                    add_liberty_desire = {opposition_penalty}
                }}
            }}
            1020 = {{ change_variable = {{ which = kgi_reforms value = 1 }} kgi_change_authority = {{ AMOUNT = -{reform_cost} }} }}
            {reform.on_enact}
            kgi_refresh_court = yes
        }}
    }}''')
    details = (f'完了した普請{reform.projects}件以上、権威{reform.authority}以上で施行。'
               f'国内大名の過半数が賛成するか、国内大名が0家なら通常施行。'
               f'過半数に届かない場合は権威{override_authority}以上で断行でき、反対家の独立欲求＋{opposition_penalty}。'
               f'いずれも権威{reform_cost}を消費する。')
    ai_effect = (f'if = {{ limit = {{ kgi_reform_needs_override = yes }} {enact} = {{ OVERRIDE = yes }} }} '
                 f'else = {{ {enact} = {{ OVERRIDE = no }} }}')
    panel_action(key, reform.decision, reform.benefit+' '+details, potential, allow, ai_effect, '1', True)
write('common/scripted_effects/kgi_reforms.txt', '\n'.join(reform_effects))

# Boundary suits use a specific defendant and a real, eligible province. Recheck at execution.
claim='region = japan_region is_capital = no OR = { is_core = ROOT is_claim = ROOT } any_neighbor_province = { owned_by = ROOT } NOT = { has_province_modifier = kgi_settlement }'
action('kgi_petition','境目の裁定を願い出る','この家が日本に持つ所領のうち、隣接した自家の中核州・請求州を提訴する。首都は対象外。','kgi_private_war = yes kgi_domestic = yes FROM = { kgi_domestic = yes }','NOT = { has_country_modifier = kgi_petition_timer } FROM = { any_owned_province = { '+claim+' } }','save_event_target_as = kgi_claimant FROM = { save_event_target_as = kgi_holder random_owned_province = { limit = { '+claim+' } save_event_target_as = kgi_dispute add_province_modifier = { name = kgi_settlement duration = 3650 } } } add_country_modifier = { name = kgi_petition_timer duration = 730 } overlord = { save_event_target_as = kgi_judge country_event = { id = kogi.20 } }')
live='kgi_court = yes event_target:kgi_holder = { is_subject_of = ROOT } event_target:kgi_claimant = { is_subject_of = ROOT } event_target:kgi_dispute = { owned_by = event_target:kgi_holder is_capital = no }'
tr('kgi_ruling_reward_tt','裁定の受諾で公儀の権威§G＋3§!（年2件まで）。')
ruling_reward = described_effect('kgi_ruling_reward_tt', '1020 = { kgi_accept_ruling = yes }')
event(20,'境目相論の評定','[kgi_claimant.GetName]が[kgi_holder.GetName]の領地[kgi_dispute.GetName]を訴えた。安堵の約束を破る場合は権威を5失う。',[
    ('現領主を安堵する。',live,'event_target:kgi_claimant = { country_event = { id = kogi.21 } }',4),
    ('旧領を認め、引き渡しを命じる。',live,'event_target:kgi_holder = { country_event = { id = kogi.22 } }',2),
    ('現境界を維持し、請求側に20を補償する。',live+' treasury = 20','add_treasury = -20 event_target:kgi_claimant = { add_treasury = 20 } '+ruling_reward,2),
    ('事情が変わったため、訴えを取り下げる。','NOT = { AND = { '+live+' } }','',1)])
casevalid='event_target:kgi_judge = { kgi_court = yes } event_target:kgi_holder = { is_subject_of = event_target:kgi_judge } event_target:kgi_claimant = { is_subject_of = event_target:kgi_judge } event_target:kgi_dispute = { owned_by = event_target:kgi_holder is_capital = no }'
for n,accept in [(21,''),(22,'''event_target:kgi_judge = { country_event = { id = kogi.23 } }''')]:
    event(n,'将軍の裁定が届く','[kgi_dispute.GetName]について、'+('当家の請求を退ける' if n==21 else '相手側に領地を引き渡す')+'との裁定である。',[
        ('裁定に従う。',casevalid,accept+ruling_reward,5),
        ('命令を拒む。',casevalid,'add_country_modifier = { name = kgi_defiance duration = 1825 } '+authority(-3),1),
        ('この裁定は失効した。','NOT = { AND = { '+casevalid+' } }','',1)])
event(23,'裁定の執行','双方が裁定を受諾し、領地を移管した。',[],hidden=True,immediate='if = { limit = { '+live+' } event_target:kgi_dispute = { if = { limit = { has_province_flag = kgi_title_@ROOT } '+authority(-5)+' } cede_province = event_target:kgi_claimant } }')
tr('kgi_censure_law_tt','幕府が「武家諸法度」を施行している。')
action('kgi_censure','法度違反を譴責する','裁定や停戦命令への不服従を解き、10ダカットの過料を科す。','kgi_court = yes FROM = { kgi_daimyo_of = { LORD = ROOT } has_country_modifier = kgi_defiance }','custom_trigger_tooltip = { tooltip = kgi_censure_law_tt 1020 = { check_variable = { which = kgi_reforms value = 3 } } } FROM = { treasury = 10 }','FROM = { remove_country_modifier = kgi_defiance add_treasury = -10 add_opinion = { who = ROOT modifier = kgi_resent } } add_treasury = 10')
for k,t in [('kgi_settlement','境目の係争記録'),('kgi_petition_timer','境目相論を提訴済み')]:
    tr(k,t)
with (mod/'common/event_modifiers/kgi_court.txt').open('a') as f:
    f.write('kgi_settlement = {}\nkgi_petition_timer = {}\n')
