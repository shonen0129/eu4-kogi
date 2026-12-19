# The extra treaty makes the publicly pledged indemnity observable, even alongside other terms.
write('common/peace_treaties/kgi_indemnity.txt','''
po_kgi_indemnity = {
    category = 6
    power_cost_base = 0
    prestige_base = 0
    ae_base = 0
    warscore_cost = { no_provinces = 15 }
    warscore_cap = 15
    requires_demand_independence = no
    is_make_subject = no
    requires_is_allowed = no
    is_visible = {
        kgi_court = yes
        FROM = { has_country_flag = kgi_front has_country_flag = kgi_cash_goal }
    }
    is_allowed = { always = yes }
    effect = {
        add_treasury = 25
        FROM = { add_treasury = -25 set_country_flag = kgi_paid country_event = { id = kogi.75 } }
    }
    ai_weight = { export_to_variable = { variable_name = ai_value value = 70 } }
}
''')
for key in ['po_kgi_indemnity','PEACE_po_kgi_indemnity','CB_ALLOWED_po_kgi_indemnity']: tr(key,'公儀への償金')
tr('po_kgi_indemnity_desc','[From.GetName]は幕府に25ダカットを支払う。公示した償金目標を達成する。')
write('common/scripted_effects/kgi_war.txt','''
kgi_declaration = {
    if = {
        limit = { has_global_flag = kgi_edict }
        1020 = { owner = { if = { limit = { kgi_court = yes is_at_war = yes } country_event = { id = kogi.49 } } } }
    }
}
# Invoked in an event rooted in the shogun. Two different wars keep separate event chains.
kgi_scan_fronts = {
    save_event_target_as = kgi_lord
    every_war_enemy_country = {
        limit = {
            NOT = { capital_scope = { region = japan_region } }
            NOT = { AND = { kgi_domestic = yes is_subject_of = event_target:kgi_lord } }
            NOT = { has_country_flag = kgi_front }
            OR = {
                is_in_war = { attacker_leader = THIS defenders = event_target:kgi_lord }
                is_in_war = { defender_leader = THIS attackers = event_target:kgi_lord }
            }
        }
        country_event = { id = kogi.50 }
    }
}
kgi_clear_front = {
    clr_country_flag = kgi_front
    clr_country_flag = kgi_attack
    clr_country_flag = kgi_defend
    clr_country_flag = kgi_aux
    clr_country_flag = kgi_aux_pledged
    clr_country_flag = kgi_goal_land
    clr_country_flag = kgi_cash_goal
    clr_country_flag = kgi_paid
    clr_country_flag = kgi_levy
    clr_country_flag = kgi_outcome_win
    clr_country_flag = kgi_outcome_loss
    clr_country_flag = kgi_left
    clr_country_flag = kgi_kyoto_scored
}
# On peace hooks ROOT is the winner and FROM is the loser. Separate peace is never a main victory.
kgi_note_result = {
    if = {
        limit = { has_global_flag = kgi_edict }
        if = {
            limit = { has_country_flag = kgi_front FROM = { has_country_flag = kgi_friend_@ROOT } }
            set_country_flag = kgi_outcome_loss
        }
        if = {
            limit = { FROM = { has_country_flag = kgi_front } has_country_flag = kgi_friend_@FROM }
            FROM = { set_country_flag = kgi_outcome_win }
        }
    }
}
''')
event(49,'陣触の記録','対外戦争の主戦国を確認する。',[],hidden=True,trigger='kgi_court = yes is_at_war = yes',immediate='kgi_scan_fronts = yes')
# This event is rooted in the foreign leader. @ROOT creates separate snapshots for concurrent foes.
record='''
    kgi_clear_front = yes
    set_country_flag = kgi_front
    save_event_target_as = kgi_foe
    every_province = { limit = { has_province_flag = kgi_docket_of_@ROOT } clr_province_flag = kgi_docket_of_@ROOT }
    capital_scope = {
        set_province_flag = kgi_docket_of_@ROOT
        save_event_target_as = kgi_docket
        clr_province_flag = kgi_docket_defend
        clr_province_flag = kgi_docket_aux
        clr_province_flag = kgi_docket_pledged
        clr_province_flag = kgi_docket_land
        clr_province_flag = kgi_docket_levy
        clr_province_flag = kgi_docket_paid
        clr_province_flag = kgi_docket_settled
        clr_province_flag = kgi_kyoto_scored
    }
    if = { limit = { is_in_war = { attacker_leader = event_target:kgi_lord defender_leader = ROOT } } set_country_flag = kgi_attack }
    else_if = { limit = { is_in_war = { attacker_leader = ROOT defender_leader = event_target:kgi_lord } } set_country_flag = kgi_defend }
    else = { set_country_flag = kgi_aux }
    if = { limit = { has_country_flag = kgi_defend } capital_scope = { set_province_flag = kgi_docket_defend } }
    if = { limit = { has_country_flag = kgi_aux } capital_scope = { set_province_flag = kgi_docket_aux } }
    event_target:kgi_lord = { every_subject_country = { country_event = { id = kogi.73 } } }
    every_country = {
        clr_country_flag = kgi_enemy_@ROOT
        clr_country_flag = kgi_friend_@ROOT
        if = { limit = { OR = { is_in_war = { attacker_leader = ROOT attackers = THIS } is_in_war = { defender_leader = ROOT defenders = THIS } } }
            set_country_flag = kgi_enemy_@ROOT }
        if = { limit = { OR = { is_in_war = { attacker_leader = ROOT defender_leader = THIS } is_in_war = { defender_leader = ROOT attacker_leader = THIS } } }
            set_country_flag = kgi_friend_@ROOT }
    }
    japan_region = {
        clr_province_flag = kgi_home_@ROOT
        if = { limit = { owner = { OR = { tag = event_target:kgi_lord AND = { kgi_domestic = yes is_subject_of = event_target:kgi_lord } } } }
            set_province_flag = kgi_home_@ROOT }
    }
    if = { limit = { has_country_flag = kgi_attack }
        if = { limit = { OR = {
            is_in_war = { attacker_leader = event_target:kgi_lord defender_leader = ROOT casus_belli = cb_conquest }
            is_in_war = { attacker_leader = event_target:kgi_lord defender_leader = ROOT casus_belli = cb_reconquest }
            is_in_war = { attacker_leader = event_target:kgi_lord defender_leader = ROOT casus_belli = cb_imperial }
        } }
        if = { limit = { any_owned_province = { is_core = event_target:kgi_lord } } random_owned_province = { limit = { is_core = event_target:kgi_lord } save_event_target_as = kgi_objective } }
        else_if = { limit = { any_owned_province = { has_port = yes } } random_owned_province = { limit = { has_port = yes } save_event_target_as = kgi_objective } }
        }
        event_target:kgi_lord = { country_event = { id = kogi.51 } }
    }
    else_if = { limit = { has_country_flag = kgi_aux } event_target:kgi_lord = { country_event = { id = kogi.53 } } }
    event_target:kgi_lord = { country_event = { id = kogi.54 days = 7 } }
'''
event(50,'戦役を登録','交戦相手と国内の保護対象を記録する。',[],hidden=True,immediate=record,trigger='NOT = { has_country_flag = kgi_front }')
ongoing='kgi_court = yes war_with = event_target:kgi_foe event_target:kgi_foe = { has_country_flag = kgi_front }'
event(51,'遠征の目的を公示する','[kgi_foe.GetName]との戦について、達成したかを諸家が確認できる目標を示す。償金を選んだ場合は、講和画面の「公儀への償金」で25ダカットを徴収する。',[
    ('[kgi_objective.GetName]を幕府または国内大名の領地にする。',ongoing+' exists = event_target:kgi_objective','event_target:kgi_foe = { set_country_flag = kgi_goal_land } event_target:kgi_docket = { set_province_flag = kgi_docket_land } country_event = { id = kogi.52 }',2),
    ('公儀への償金を要求する。',ongoing,'event_target:kgi_foe = { set_country_flag = kgi_cash_goal } country_event = { id = kogi.52 }',2),
    ('陣触を取り下げる。','NOT = { AND = { '+ongoing+' } }','',1)])
event(52,'遠征の軍役','直轄軍で費用を賄うか、大名一 家に奉公を命じるか。軍役を命じた家には戦後に20ダカットの恩賞を約す。'.replace(' ',''),[
    ('直轄の兵と財で戦う。','','',3),
    ('諸家に軍役を求める。',ongoing+' any_subject_country = { kgi_domestic = yes }','random_subject_country = { limit = { kgi_domestic = yes } save_event_target_as = kgi_muster } event_target:kgi_foe = { set_country_flag = kgi_levy } event_target:kgi_muster = { country_event = { id = kogi.59 } }',2)])
tr('kgi_service_law_tt','幕府が「諸家の軍役」を施行している。')
event(59,'将軍より出兵の陣触','[kgi_lord.GetName]から人員の供出を命じられた。幕府は戦後20ダカットの恩賞を約している。',[
    ('兵を供出する。','event_target:kgi_lord = { war_with = event_target:kgi_foe } manpower = 1','add_manpower = -1 event_target:kgi_lord = { add_manpower = 1 }',5),
    ('軍役帳に従い、15ダカットを金納する。','event_target:kgi_lord = { war_with = event_target:kgi_foe } treasury = 15 custom_trigger_tooltip = { tooltip = kgi_service_law_tt 1020 = { check_variable = { which = kgi_reforms value = 2 } } }','add_treasury = -15 event_target:kgi_lord = { add_treasury = 15 }',2),
    ('動員を辞退する。','','event_target:kgi_foe = { clr_country_flag = kgi_levy }',1)])
event(53,'同盟への援軍を公約するか','[kgi_foe.GetName]との戦では他国が主戦国となる。公約時は同盟の勝利で権威＋2、敗北・単独離脱で－1、白紙和平で0。',[
    ('終戦まで援軍を送ると誓う。',ongoing,'event_target:kgi_foe = { set_country_flag = kgi_aux_pledged } event_target:kgi_docket = { set_province_flag = kgi_docket_pledged }',2),('公約は控える。','','',2)])
# Keep the chain on the shogun so a fully annexed opponent cannot swallow the result.
watch='''
if = { limit = { event_target:kgi_docket = { has_province_flag = kgi_docket_settled } } }
else_if = { limit = { NOT = { has_global_flag = kgi_edict } }
    event_target:kgi_foe = { kgi_clear_front = yes }
}
else_if = { limit = { exists = event_target:kgi_foe war_with = event_target:kgi_foe }
    event_target:kgi_foe = { country_event = { id = kogi.76 } }
    country_event = { id = kogi.54 days = 7 }
}
else_if = { limit = { exists = event_target:kgi_foe }
    event_target:kgi_docket = { set_province_flag = kgi_docket_settled }
    event_target:kgi_foe = { country_event = { id = kogi.55 } }
}
else = {
    event_target:kgi_docket = { set_province_flag = kgi_docket_settled }
    if = { limit = { OR = { NOT = { kgi_court = yes } event_target:kgi_docket = { has_province_flag = kgi_kyoto_scored } } } }
    else_if = { limit = { event_target:kgi_docket = { has_province_flag = kgi_docket_defend } } country_event = { id = kogi.61 } }
    else_if = { limit = { event_target:kgi_docket = { has_province_flag = kgi_docket_aux } }
        if = { limit = { event_target:kgi_docket = { has_province_flag = kgi_docket_pledged } } country_event = { id = kogi.68 } }
    }
    else_if = { limit = { event_target:kgi_docket = { has_province_flag = kgi_docket_land } exists = event_target:kgi_objective event_target:kgi_objective = { owner = { OR = { tag = ROOT AND = { kgi_domestic = yes is_subject_of = ROOT } } } } } country_event = { id = kogi.62 } }
    else_if = { limit = { event_target:kgi_docket = { has_province_flag = kgi_docket_paid } } country_event = { id = kogi.62 } }
    else = { country_event = { id = kogi.63 } }
    if = { limit = { event_target:kgi_docket = { has_province_flag = kgi_docket_levy } }
        country_event = { id = kogi.58 }
    }
}
'''
event(54,'戦役を照合','講和の有無を照合する。',[],hidden=True,immediate=watch)
# Use a main peace signal to classify concessions. Scripted white peace has no trophy.
def notify(n): return 'event_target:kgi_lord = { country_event = { id = kogi.'+str(n)+' } }'
lost='has_province_flag = kgi_home_@ROOT owner = { has_country_flag = kgi_enemy_@ROOT }'
rules=[
    ('1020 = { '+lost+' }',66),
    ('japan_region = { '+lost+' }',65),
    ('has_country_flag = kgi_defend has_country_flag = kgi_outcome_loss',64),
    ('has_country_flag = kgi_defend',61),
    ('has_country_flag = kgi_attack has_country_flag = kgi_outcome_loss',67),
    ('has_country_flag = kgi_attack OR = { has_country_flag = kgi_paid AND = { has_country_flag = kgi_goal_land exists = event_target:kgi_objective event_target:kgi_objective = { owner = { OR = { tag = event_target:kgi_lord AND = { kgi_domestic = yes is_subject_of = event_target:kgi_lord } } } } } }',62),
    ('has_country_flag = kgi_attack',63),
    ('has_country_flag = kgi_aux_pledged NOT = { has_country_flag = kgi_left } has_country_flag = kgi_outcome_win',68),
    ('has_country_flag = kgi_aux_pledged OR = { has_country_flag = kgi_outcome_loss has_country_flag = kgi_left }',69)]
settle='\n'.join(('if' if i==0 else 'else_if')+' = { limit = { '+c+' } '+notify(n)+' }' for i,(c,n) in enumerate(rules))
# A pledged ally can finish with a white peace and no authority change.
settle+='\nelse_if = { limit = { has_country_flag = kgi_aux_pledged } 1020 = { set_variable = { which = kgi_last_war value = 71 } } }'
settle='if = { limit = { has_country_flag = kgi_aux_pledged any_war_enemy_country = { has_country_flag = kgi_friend_@ROOT } } set_country_flag = kgi_left }\n'+settle
settle='if = { limit = { has_country_flag = kgi_kyoto_scored } }\nelse = { '+settle+' }'
settle+='\nif = { limit = { has_country_flag = kgi_levy } event_target:kgi_lord = { country_event = { id = kogi.58 } } }\nkgi_clear_front = yes'
event(55,'戦役の精算','公儀が一戦の結果を記録する。',[],hidden=True,immediate=settle,trigger='has_country_flag = kgi_front has_global_flag = kgi_edict')
event(74,'恩賞の宛先','役帳を照合する。',[],hidden=True,immediate='if = { limit = { event_target:kgi_docket = { has_province_flag = kgi_contributor_@ROOT } } set_country_flag = kgi_reward_lookup }')
event(58,'遠征の恩賞' ,'軍役を果たした家に20ダカットを約束している。',[
    ('約束の恩賞を支払う。','treasury = 20 exists = event_target:kgi_creditor event_target:kgi_creditor = { is_subject_of = ROOT }','event_target:kgi_creditor = { add_treasury = 20 add_opinion = { who = ROOT modifier = kgi_favour } } add_treasury = -20',10),
    ('恩賞を反故にする。権威－5。','exists = event_target:kgi_creditor event_target:kgi_creditor = { is_subject_of = ROOT }','event_target:kgi_creditor = { add_opinion = { who = ROOT modifier = kgi_resent } } '+authority(-5),0),
    ('対象の家が幕府を離れた。','OR = { NOT = { exists = event_target:kgi_creditor } event_target:kgi_creditor = { NOT = { is_subject_of = ROOT } } }','',1)],immediate='every_subject_country = { clr_country_flag = kgi_reward_lookup country_event = { id = kogi.74 } } random_subject_country = { limit = { has_country_flag = kgi_reward_lookup } save_event_target_as = kgi_creditor clr_country_flag = kgi_reward_lookup }')
event(71,'軍役の受領','担当大名を遠征帳に記す。',[],hidden=True,immediate='event_target:kgi_docket = { set_province_flag = kgi_docket_levy set_province_flag = kgi_contributor_@ROOT }')
event(73,'役帳の更新','以前の負担を清算する。',[],hidden=True,immediate='event_target:kgi_docket = { clr_province_flag = kgi_contributor_@ROOT }')
event(75,'償金入帳','公儀への償金の受領を記録する。',[],hidden=True,immediate='every_province = { limit = { has_province_flag = kgi_docket_of_@ROOT } set_province_flag = kgi_docket_paid }')
event(76,'陣容の更新','新たに参戦した国を確認する。',[],hidden=True,immediate='event_target:kgi_lord = { every_war_enemy_country = { limit = { OR = { is_in_war = { attacker_leader = ROOT attackers = THIS } is_in_war = { defender_leader = ROOT defenders = THIS } } } set_country_flag = kgi_enemy_@ROOT } }')
# Save the contributing house against the foe in a context with the foe as ROOT.
# This lets concurrent levies and postwar receipts survive delayed event branches and saves.

def outcome(result, amount):
    return authority(amount) + ' hidden_effect = { 1020 = { set_variable = { which = kgi_last_war value = '+str(result)+' } } }'

war_records = {70: '遠征の再達成　＋1', 71: '援軍の白紙和平　0'}
for i,(title,message,n) in enumerate([
    ('外敵を退けた','保護下の日本領を守り抜いた。',5),
    ('遠征の公約を達成','領土または償金の公約を果たした。同じ相手から十年以内に再度得る権威は＋1。',5),
    ('遠征軍が帰還','掲げた目標を実現できなかった。',-3),
    ('防衛戦で譲歩','領地は守ったが、幕府側が敗戦の講和を受け入れた。',-2),
    ('所領安堵が破られた','日本国内の保護領を敵方に割譲した。',-8),
    ('京都を失陥','幕府は京都を敵方に明け渡した。',-12),
    ('海外遠征の敗北','幕府は遠征先で講和条件を呑んだ。',-6),
    ('援軍の公約を果たした','同盟側の勝利まで援軍を続けた。',2),
    ('援軍の公約に失敗','同盟側が敗北したか、幕府が単独で戦線を離れた。',-1)],61):
    war_records[i] = title + '　' + ('＋' if n > 0 else '－') + str(abs(n))
    eff=outcome(i,n)
    if i==62:
        eff='if = { limit = { event_target:kgi_foe = { has_country_modifier = kgi_repeat } } '+outcome(70,1)+' } else = { '+eff+' } event_target:kgi_foe = { add_country_modifier = { name = kgi_repeat duration = 3650 hidden = yes } }'
    if i in (61,62):
        eff += ' hidden_effect = { kgi_complete_'+('defence' if i==61 else 'expedition')+' = yes }'
    event(i,title,message+' 公儀の権威は現在 [1020.kgi_authority.GetValue]／100。',[('帳面に記せ。','','',1)],immediate=eff)
tr('kgi_repeat','直近の公儀遠征')
tr('desc_kgi_repeat','同じ相手との遠征で再び公約を果たしても、十年以内は公儀の権威の上昇が1に限られる。')
with (mod/'common/event_modifiers/kgi_court.txt').open('a') as f: f.write('kgi_repeat = {}\n')
event(60,'軍役の記帳','供出した家を記録する。',[],hidden=True,immediate='event_target:kgi_muster = { country_event = { id = kogi.71 } }')
for i,e in enumerate(events):
    if 'id = kogi.59\n' in e:
        events[i]=e.replace('event_target:kgi_lord = { add_manpower = 1 }','event_target:kgi_lord = { add_manpower = 1 } event_target:kgi_foe = { country_event = { id = kogi.60 } }').replace('event_target:kgi_lord = { add_treasury = 15 }','event_target:kgi_lord = { add_treasury = 15 } event_target:kgi_foe = { country_event = { id = kogi.60 } }')
