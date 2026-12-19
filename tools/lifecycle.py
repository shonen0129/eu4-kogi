write('common/on_actions/kgi_court.txt','''
on_startup = {
    kgi_court_pulse = yes
}
on_monthly_pulse = {
    kgi_court_pulse = yes
    if = { limit = { kgi_court = yes is_at_war = yes } country_event = { id = kogi.49 } }
}
on_yearly_pulse = {
    if = {
        limit = { ai = yes kgi_preparing_edict = yes dip_power = 85 any_subject_country = { kgi_can_sign = yes } }
        random_subject_country = { limit = { kgi_can_sign = yes } kgi_record_oath = yes }
        kgi_count_support = yes
    }
    if = { limit = { kgi_court = yes }
        1020 = { set_variable = { which = kgi_annual_cases value = 0 } kgi_open_year = yes }
        if = { limit = { NOT = { kgi_internal_conflict = yes } } 1020 = { kgi_change_authority = { AMOUNT = 2 } } }
        if = { limit = { ai = yes } kgi_ai_order = yes }
        if = { limit = { any_subject_country = { kgi_domestic = yes ai = yes } } random = { chance = 20 random_subject_country = { limit = { kgi_domestic = yes ai = yes } country_event = { id = kogi.24 } } } }
    }
}
on_new_monarch = {
    if = {
        limit = { kgi_court = yes }
        1020 = {
            # Read the reform level directly, even before an older save's modifiers refresh.
            if = {
                limit = { check_variable = { which = kgi_reforms value = 3 } }
                kgi_change_authority = { AMOUNT = -5 }
            }
            else = { kgi_change_authority = { AMOUNT = -10 } }
        }
    }
}
on_main_war_won = { kgi_note_result = yes }
on_separate_war_lost = {
    if = { limit = { kgi_court = yes FROM = { has_country_flag = kgi_front has_country_flag = kgi_aux } } FROM = { set_country_flag = kgi_left } }
}
on_separate_war_won = {
    if = { limit = { kgi_court = yes FROM = { has_country_flag = kgi_front has_country_flag = kgi_aux } } FROM = { set_country_flag = kgi_left } }
}
on_core = {
    if = { limit = { has_global_flag = kgi_edict } kgi_sync_survey = yes }
}
# ROOT is the overlord, FROM is the subject.
on_dependency_gained = {
    FROM = { kgi_sync_assurance = yes }
}
on_dependency_lost = {
    FROM = {
        if = { limit = { has_country_modifier = kgi_assurance } remove_country_modifier = kgi_assurance }
        if = { limit = { has_country_modifier = kgi_order_favour } remove_country_modifier = kgi_order_favour }
    }
}
on_province_owner_change = {
    if = { limit = { has_global_flag = kgi_edict } kgi_sync_survey = yes }
    if = { limit = { province_id = 1020 has_global_flag = kgi_edict }
        clr_province_flag = kgi_kyoto_transfer_booked
        FROM = { save_event_target_as = kgi_previous_lord }
        owner = { if = { limit = { has_country_flag = kgi_front } country_event = { id = kogi.78 } } }
        if = { limit = { NOT = { has_province_flag = kgi_kyoto_transfer_booked } }
            every_country = { limit = { has_country_flag = kgi_front } country_event = { id = kogi.78 } }
        }
        FROM = { kgi_clear_court_bonuses = yes }
        # Carry the existing register across a change of shogun, including through an interregnum.
        if = { limit = { check_variable = { which = kgi_reforms value = 1 } }
            owner = {
                japan_region = {
                    limit = { has_province_flag = kgi_title_@FROM }
                    set_province_flag = kgi_title_@PREV
                }
            }
        }
        owner = {
            # Vanilla may promote a daimyo via scripted independence without a dependency-lost hook.
            kgi_sync_assurance = yes
            country_event = { id = kogi.31 days = 1 }
        }
    }
}
''')
event(31,'新幕府への引き継ぎ','京都の帳面と施行済みの改革を引き継ぐ。',[],hidden=True,
      trigger='kgi_court = yes',immediate='kgi_refresh_court = yes')
# AI can initiate a suit even though it does not send arbitrary custom diplomatic actions.
event(24,'領地の訴え','大名は近隣の係争州を評定に送る。',[],hidden=True,
      trigger='kgi_domestic = yes overlord = { kgi_court = yes } NOT = { has_country_modifier = kgi_petition_timer }',
      immediate='''save_event_target_as = kgi_claimant
        overlord = { save_event_target_as = kgi_judge }
        random_neighbor_country = { limit = {
            kgi_domestic = yes is_subject_of = event_target:kgi_judge
            any_owned_province = { '''+claim+''' }
        }
        save_event_target_as = kgi_holder
        random_owned_province = { limit = { '''+claim+''' } save_event_target_as = kgi_dispute add_province_modifier = { name = kgi_settlement duration = 3650 } }
        ROOT = { add_country_modifier = { name = kgi_petition_timer duration = 730 } }
        event_target:kgi_judge = { country_event = { id = kogi.20 } }
    }''')
# An existing internal war is negotiated only between its two original leaders.
# Foreign participation in any of their wars conservatively rules out forced peace.
stop='''save_event_target_as = kgi_attacker
    every_war_enemy_country = {
        limit = { kgi_daimyo_of = { LORD = event_target:kgi_judge } is_in_war = { attacker_leader = ROOT defender_leader = THIS } }
        save_event_target_as = kgi_defender
        ROOT = { country_event = { id = kogi.26 } }
    }'''
event(25,'停戦命令の送達','大名の私戦を確認する。',[],hidden=True,immediate=stop)
safe='''event_target:kgi_judge = { kgi_court = yes }
    event_target:kgi_attacker = { kgi_daimyo_of = { LORD = event_target:kgi_judge }
        is_in_war = { attacker_leader = event_target:kgi_attacker defender_leader = event_target:kgi_defender }
        NOT = { any_war_enemy_country = { NOT = { is_subject_of = event_target:kgi_judge } } } }
    event_target:kgi_defender = { kgi_daimyo_of = { LORD = event_target:kgi_judge }
        NOT = { any_war_enemy_country = { NOT = { is_subject_of = event_target:kgi_judge } } } }'''
for n in [26,27]:
    event(n,'私戦への停戦命令','[kgi_judge.GetName]は[kgi_attacker.GetName]と[kgi_defender.GetName]に停戦を求めた。両主戦国が受諾すれば現境界で講和する。',[
        ('停戦を受諾する。',safe,'event_target:kgi_defender = { country_event = { id = kogi.27 } }' if n==26 else 'white_peace = event_target:kgi_attacker',6),
        ('命令を拒み、戦を続ける。',safe,'add_country_modifier = { name = kgi_defiance duration = 1825 } '+authority(-3),1),
        ('関係国が変わった。講和は各家に委ねる。','NOT = { AND = { '+safe+' } }','',1)])
event(78,'京都失陥の記帳','京都の割譲を講和より先に記録する。旧幕府が滅亡しても公儀の帳面に残る。',[],hidden=True,trigger='''
    NOT = { has_country_flag = kgi_kyoto_scored }
    1020 = { has_province_flag = kgi_home_@ROOT NOT = { has_province_flag = kgi_kyoto_transfer_booked } owner = { has_country_flag = kgi_enemy_@ROOT } }
''',immediate='''
    1020 = { set_province_flag = kgi_kyoto_transfer_booked kgi_change_authority = { AMOUNT = -12 } set_variable = { which = kgi_last_war value = 66 } }
    set_country_flag = kgi_kyoto_scored
    every_province = { limit = { has_province_flag = kgi_docket_of_@ROOT } set_province_flag = kgi_kyoto_scored }
    if = { limit = { exists = event_target:kgi_previous_lord } event_target:kgi_previous_lord = { country_event = { id = kogi.79 } } }
''')
event(79,'京都を明け渡した','京都の失陥により公儀の権威は12低下した。この戦争について講和時に重ねて減点することはない。',[('帳面に記せ。','','',1)])
