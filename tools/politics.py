write('common/event_modifiers/kgi_court.txt','''
kgi_port = { province_trade_power_modifier = 0.35 }
kgi_road = { local_friendly_movement_speed = 0.20 supply_limit_modifier = 0.20 }
kgi_store = { local_unrest = -2 local_manpower_modifier = 0.15 }
kgi_defiance = { diplomatic_reputation = -1 }
kgi_honoured = { diplomatic_reputation = 1 }
kgi_service = { land_forcelimit_modifier = 0.05 }
kgi_compact = { diplomatic_reputation = 1 vassal_income = 0.10 }
''')
for key,name in {'port':'公儀の指定港','road':'街道と宿駅','store':'公儀の備蓄蔵','defiance':'裁定への不服従','honoured':'公儀への奉公','service':'軍役帳','compact':'幕藩体制'}.items(): tr('kgi_'+key,name)
write('common/opinion_modifiers/kgi_opinion.txt','''
kgi_favour = { opinion = 20 yearly_decay = 2 }
kgi_resent = { opinion = -25 yearly_decay = 2 }
kgi_favouritism = { opinion = -10 yearly_decay = 2 }
''')
tr('kgi_favour','公儀による恩顧')
tr('kgi_resent','公儀への不満')
tr('kgi_favouritism','普請奉行の偏り')
action('kgi_appoint','次の普請奉行に指名する','次の評定の事業をこの家に委ねる。評定前に指名し直せる。','kgi_court = yes FROM = { kgi_domestic = yes is_subject_of = ROOT }','FROM = { NOT = { has_country_flag = kgi_nominee } }','every_subject_country = { clr_country_flag = kgi_nominee } FROM = { set_country_flag = kgi_nominee }')
decision('kgi_volunteer','公儀の普請を願い出る','将軍に次の事業への参加を願い出る。将軍の指名がないときは志願した家が優先される。','kgi_domestic = yes overlord = { kgi_court = yes }','NOT = { has_country_flag = kgi_volunteer_flag }','set_country_flag = kgi_volunteer_flag','1')
tr('kgi_council_funds_tt','幕府の資金が30ダカット以上、または国内大名がいて幕府の資金が15ダカット以上。')
decision('kgi_convene','五年の評定を開く',
    '国内大名がいれば、外交画面で奉行を指名できる。着手金は幕府が30ダカットを負担するか、大名と各15ダカットを出す。国内大名が0家なら、直臣を奉行に任じて幕府の資金30ダカットで直轄領を整える。二年後の恩賞は10ダカット。',
    'kgi_court = yes',
    '''kgi_council_due = yes
       custom_trigger_tooltip = { tooltip = kgi_council_funds_tt
           OR = { treasury = 30 AND = { treasury = 15 any_subject_country = { kgi_domestic = yes } } }
       }''',
    '''if = { limit = { any_subject_country = { kgi_domestic = yes } } country_event = { id = kogi.10 } }
       else = { country_event = { id = kogi.80 } }''','1',True)
choose='''save_event_target_as = kgi_lord
    if = { limit = { any_subject_country = { kgi_domestic = yes has_country_flag = kgi_nominee } }
        random_subject_country = { limit = { kgi_domestic = yes has_country_flag = kgi_nominee } save_event_target_as = kgi_host } }
    else_if = { limit = { any_subject_country = { kgi_domestic = yes has_country_flag = kgi_volunteer_flag } }
        random_subject_country = { limit = { kgi_domestic = yes has_country_flag = kgi_volunteer_flag } save_event_target_as = kgi_host } }
    else = { random_subject_country = { limit = { kgi_domestic = yes } save_event_target_as = kgi_host } }
    event_target:kgi_host = {
        if = { limit = { capital_scope = { region = japan_region } }
            capital_scope = { save_event_target_as = kgi_site } }
        else = { random_owned_province = { limit = { region = japan_region } save_event_target_as = kgi_site } }
        random_owned_province = { limit = { region = japan_region has_port = yes } save_event_target_as = kgi_port_site }
    }'''
projects=[('port','港と航路を整える','event_target:kgi_port_site','交易力＋35%'),('store','蔵を設ける','event_target:kgi_site','不穏度－2・人的資源＋15%'),('road','街道と宿駅を整える','event_target:kgi_site','友軍の移動速度・補給限界＋20%')]
opts=[]
for index,(code,title,site,bonus) in enumerate(projects):
    opts.append((title+'（'+bonus+'）','exists = event_target:kgi_port_site' if code=='port' else '',site+' = { save_event_target_as = kgi_worksite } country_event = { id = kogi.'+str(11+index)+' }',1))
opts.append(('今回は見送る。','','',0))
event(10,'五年の評定','奉行候補は[kgi_host.GetName]。蔵・街道の候補地は同家の所領[kgi_site.GetName]。港の普請には日本地方に同家の港が必要となる。',opts,choose,trigger='kgi_court = yes')
retainer_options = []
for index,(code,title,site,bonus) in enumerate(projects):
    schedule = f'''1020 = {{ clr_province_flag = kgi_council_date set_province_flag = kgi_council_date }}
        country_event = {{ id = kogi.{14+index} days = 730 }}'''
    can_commission = f'kgi_can_appoint_retainer = yes exists = {site} {site} = {{ owned_by = ROOT region = japan_region }}'
    commission = f'''{site} = {{ save_event_target_as = kgi_worksite }}
        add_treasury = -30
        {schedule}'''
    retainer_options.append((
        f'[{site.removeprefix("event_target:")}.GetName]で{title}（{bonus}）', can_commission,
        f'if = {{ limit = {{ {can_commission} }} {commission} }}', 1))
    started='''if = { limit = { event_target:kgi_host = { has_country_flag = kgi_last_host } }
            every_subject_country = { limit = { kgi_domestic = yes NOT = { tag = event_target:kgi_host } } add_opinion = { who = ROOT modifier = kgi_favouritism } } }
        every_subject_country = { clr_country_flag = kgi_last_host }
        event_target:kgi_host = {
            set_country_flag = kgi_last_host
            clr_country_flag = kgi_nominee clr_country_flag = kgi_volunteer_flag
        } '''+schedule
    conditions='kgi_court = yes kgi_council_due = yes event_target:kgi_host = { is_subject_of = ROOT }'
    event(11+index,title,'[kgi_worksite.GetName]で着工する。幕府が全額を出せば奉行は恩を感じる。共同負担なら幕府の支出は減るが、奉行も金庫から支払う。',[
        ('公儀が30ダカットを出す。',conditions+' treasury = 30','add_treasury = -30 event_target:kgi_host = { add_opinion = { who = ROOT modifier = kgi_favour } } '+started,2),
        ('公儀と奉行が15ダカットずつ出す。',conditions+' treasury = 15 event_target:kgi_host = { treasury = 15 }','add_treasury = -15 event_target:kgi_host = { add_treasury = -15 } '+started,1),
        ('着工を延期する。','','',0)])
    # The commissioning shogun holds the worksite for a retainer. Older daimyo projects keep their original host.
    valid='kgi_court = yes event_target:kgi_host = { OR = { tag = ROOT is_subject_of = ROOT } } event_target:kgi_worksite = { owned_by = event_target:kgi_host }'
    complete='event_target:kgi_worksite = { add_province_modifier = { name = kgi_'+code+' duration = 5475 } } 1020 = { change_variable = { which = kgi_projects value = 1 } } '
    event(14+index,'普請の検分','普請奉行から[kgi_worksite.GetName]の完成報告が届いた。恩賞に10ダカットを約束している。施設の効力は15年間続く。',[
        ('恩賞を支払う。権威＋4。',valid+' treasury = 10','add_treasury = -10 event_target:kgi_host = { if = { limit = { is_subject_of = ROOT } add_treasury = 10 add_country_modifier = { name = kgi_honoured duration = 1825 } } } '+complete+authority(4),10),
        ('恩賞を反故にする。権威－5。',valid,complete+'event_target:kgi_host = { if = { limit = { is_subject_of = ROOT } add_opinion = { who = ROOT modifier = kgi_resent } } } '+authority(-5),0),
        ('領主または幕府の交代により計画を清算する。','NOT = { AND = { '+valid+' } }','',1)])
retainer_options.append(('任命を見送る。','','',0))
event(80,'五年の評定 ― 直臣を普請奉行に任じる',
    '幕府の直臣に委ねる普請を選ぶ。任命と同時に幕府の蔵から着手金30ダカットを出す。二年後の検分で支払う恩賞は10ダカット。港は日本地方に直轄の港があるときに選べる。',
    retainer_options, immediate='''save_event_target_as = kgi_host
        random_owned_province = { limit = { region = japan_region } save_event_target_as = kgi_site }
        random_owned_province = { limit = { region = japan_region has_port = yes } save_event_target_as = kgi_port_site }''',
    trigger='kgi_can_appoint_retainer = yes')
decision('kgi_open_stores','備蓄蔵を開く','荒廃度5以上の自領にある公儀の蔵を開き、荒廃を10軽減する。備蓄を消費する。','OR = { kgi_court = yes AND = { kgi_domestic = yes overlord = { kgi_court = yes } } } any_owned_province = { has_province_modifier = kgi_store }','any_owned_province = { has_province_modifier = kgi_store devastation = 5 }','random_owned_province = { limit = { has_province_modifier = kgi_store devastation = 5 } remove_province_modifier = kgi_store add_devastation = -10 }', '1')
# Reform votes reflect the proposal being considered.
for i,(name,bonus) in enumerate([
    ('所領安堵帳を整える','現在の大名領を登録する。安堵を破る裁定には権威の代償が生じる。'),
    ('諸家の軍役を定める','幕府の陸軍扶養限界＋5%。遠征の軍役を金納できる。'),
    ('武家諸法度を公布する','裁定に背いた家への譴責・過料が可能になる。'),
    ('幕藩体制を確立する','幕府の外交評判＋1、属国収入＋10%。大名を保ったまま改革を完成させる。')
],1):
    req='1020 = { check_variable = { which = kgi_reforms value = '+str(i-1)+' } NOT = { check_variable = { which = kgi_reforms value = '+str(i)+' } } }'
    cond='1020 = { check_variable = { which = kgi_projects value = '+str(i)+' } check_variable = { which = kgi_authority value = '+str(50+i*5)+' } } OR = { check_variable = { which = kgi_balance value = 1 } 1020 = { check_variable = { which = kgi_authority value = 80 } } }'
    eff='if = { limit = { NOT = { check_variable = { which = kgi_balance value = 1 } } } every_subject_country = { limit = { kgi_domestic = yes NOT = { kgi_votes_for_reform = yes } } add_liberty_desire = 10 } } 1020 = { change_variable = { which = kgi_reforms value = 1 } kgi_change_authority = { AMOUNT = -10 } }'
    if i==1: eff+=' every_subject_country = { limit = { kgi_domestic = yes } every_owned_province = { limit = { region = japan_region } set_province_flag = kgi_title_@ROOT } }'
    if i==2: eff+=' add_country_modifier = { name = kgi_service duration = -1 }'
    if i==4: eff+=' add_country_modifier = { name = kgi_compact duration = -1 }'
    decision('kgi_reform_'+str(i),name,bonus+' 完了事業'+str(i)+'件、権威'+str(50+i*5)+'。賛成 [Root.kgi_votes.GetValue]／[Root.kgi_houses.GetValue] 家。過半数支持が必要。権威80で断行可能（反対家の独立欲求＋10）。施行に権威10を消費。','kgi_court = yes '+req,cond,'hidden_effect = { kgi_count_support = yes } if = { limit = { '+cond+' } '+eff+' }','1',True)

# Boundary suits use a specific defendant and a real, eligible province. Recheck at execution.
claim='region = japan_region is_capital = no OR = { is_core = ROOT is_claim = ROOT } any_neighbor_province = { owned_by = ROOT } NOT = { has_province_modifier = kgi_settlement }'
action('kgi_petition','境目の裁定を願い出る','この家が領有する、隣接した自家の中核州・請求州を提訴する。首都は対象外。','kgi_private_war = yes','NOT = { has_country_modifier = kgi_petition_timer } FROM = { any_owned_province = { '+claim+' } }','save_event_target_as = kgi_claimant FROM = { save_event_target_as = kgi_holder random_owned_province = { limit = { '+claim+' } save_event_target_as = kgi_dispute add_province_modifier = { name = kgi_settlement duration = 3650 } } } add_country_modifier = { name = kgi_petition_timer duration = 730 } overlord = { save_event_target_as = kgi_judge country_event = { id = kogi.20 } }')
live='kgi_court = yes event_target:kgi_holder = { is_subject_of = ROOT } event_target:kgi_claimant = { is_subject_of = ROOT } event_target:kgi_dispute = { owned_by = event_target:kgi_holder is_capital = no }'
event(20,'境目相論の評定','[kgi_claimant.GetName]が[kgi_holder.GetName]の領地[kgi_dispute.GetName]を訴えた。安堵の約束を破る場合は権威を5失う。',[
    ('現領主を安堵する。',live,'event_target:kgi_claimant = { country_event = { id = kogi.21 } }',4),
    ('旧領を認め、引き渡しを命じる。',live,'event_target:kgi_holder = { country_event = { id = kogi.22 } }',2),
    ('現境界を維持し、請求側に20を補償する。',live+' treasury = 20','add_treasury = -20 event_target:kgi_claimant = { add_treasury = 20 } '+'1020 = { kgi_accept_ruling = yes }',2),
    ('事情が変わったため、訴えを取り下げる。','NOT = { AND = { '+live+' } }','',1)])
casevalid='event_target:kgi_judge = { kgi_court = yes } event_target:kgi_holder = { is_subject_of = event_target:kgi_judge } event_target:kgi_claimant = { is_subject_of = event_target:kgi_judge } event_target:kgi_dispute = { owned_by = event_target:kgi_holder is_capital = no }'
for n,accept in [(21,''),(22,'''event_target:kgi_judge = { country_event = { id = kogi.23 } }''')]:
    event(n,'将軍の裁定が届く','[kgi_dispute.GetName]について、'+('当家の請求を退ける' if n==21 else '相手側に領地を引き渡す')+'との裁定である。',[
        ('裁定に従う。',casevalid,accept+'1020 = { kgi_accept_ruling = yes }',5),
        ('命令を拒む。',casevalid,'add_country_modifier = { name = kgi_defiance duration = 1825 } '+authority(-3),1),
        ('この裁定は失効した。','NOT = { AND = { '+casevalid+' } }','',1)])
event(23,'裁定の執行','双方が裁定を受諾し、領地を移管した。',[],hidden=True,immediate='if = { limit = { '+live+' } event_target:kgi_dispute = { if = { limit = { has_province_flag = kgi_title_@ROOT } '+authority(-5)+' } cede_province = event_target:kgi_claimant } }')
action('kgi_censure','法度違反を譴責する','裁定拒否を取り消させ、10ダカットの過料を科す。','kgi_court = yes FROM = { kgi_domestic = yes is_subject_of = ROOT has_country_modifier = kgi_defiance }','1020 = { check_variable = { which = kgi_reforms value = 3 } } FROM = { treasury = 10 }','FROM = { remove_country_modifier = kgi_defiance add_treasury = -10 add_opinion = { who = ROOT modifier = kgi_resent } } add_treasury = 10')
for k,t in [('kgi_settlement','境目の係争記録'),('kgi_petition_timer','境目相論を提訴済み')]:
    tr(k,t)
with (mod/'common/event_modifiers/kgi_court.txt').open('a') as f:
    f.write('kgi_settlement = {}\nkgi_petition_timer = {}\n')
