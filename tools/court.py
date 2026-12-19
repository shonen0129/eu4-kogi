write('common/scripted_triggers/kgi_court.txt', '''
kgi_shogun = {
    has_reform = shogunate
    owns = 1020
}
kgi_court = {
    kgi_shogun = yes
    has_global_flag = kgi_edict
}
kgi_survey_active = {
    kgi_court = yes
    1020 = { check_variable = { which = kgi_reforms value = 1 } }
}
# The peace edict follows allegiance, even when a house has no land in Japan.
kgi_daimyo_of = {
    is_subject_of_type = daimyo_vassal
    is_subject_of = $LORD$
}
kgi_domestic = {
    is_subject_of_type = daimyo_vassal
    any_owned_province = { region = japan_region }
}
kgi_council_due = {
    1020 = {
        OR = {
            NOT = { has_province_flag = kgi_council_date }
            had_province_flag = { flag = kgi_council_date days = 1825 }
        }
    }
}
# Province scope. ROOT is the commissioning shogun.
kgi_works_in_japan = { region = japan_region }
kgi_works_home_available = {
    event_target:kgi_host = {
        any_owned_province = { region = japan_region }
        OR = { NOT = { tag = ROOT } NOT = { any_subject_country = { kgi_domestic = yes } } }
    }
}
kgi_works_abroad_available = {
    event_target:kgi_host = { any_owned_province = { NOT = { region = japan_region } } }
}
kgi_retainer_worksite = {
    owned_by = ROOT
    OR = {
        NOT = { region = japan_region }
        ROOT = { NOT = { any_subject_country = { kgi_domestic = yes } } }
    }
}
kgi_can_appoint_retainer = {
    kgi_court = yes
    kgi_council_due = yes
    OR = {
        NOT = { any_subject_country = { kgi_domestic = yes } }
        any_owned_province = { NOT = { region = japan_region } }
    }
    treasury = 30
}
# Current country = daimyo. $LORD$ is the shogun.
kgi_willing_to_swear = {
    has_opinion = { who = $LORD$ value = 100 }
    NOT = { liberty_desire = 25 }
}
# Current country = potential signatory, ROOT = shogun.
kgi_can_sign = {
    kgi_domestic = yes
    is_subject_of = ROOT
    kgi_willing_to_swear = { LORD = ROOT }
    custom_trigger_tooltip = {
        tooltip = kgi_unsigned_tt
        NOT = { has_country_flag = kgi_guaranteed_@ROOT }
    }
}
kgi_sworn_house = {
    kgi_domestic = yes
    is_subject_of = $LORD$
    has_country_flag = kgi_guaranteed_@$LORD$
    kgi_willing_to_swear = { LORD = $LORD$ }
}
kgi_preparing_edict = {
    kgi_shogun = yes
    NOT = { has_global_flag = kgi_edict }
}
kgi_supporter = {
    kgi_domestic = yes
    is_subject_of = $LORD$
    OR = {
        has_country_flag = kgi_guaranteed_@$LORD$
        AND = {
            NOT = { liberty_desire = 50 }
            has_opinion = { who = $LORD$ value = 75 }
        }
    }
}
# Support for the next reform depends on what that house stands to gain.
kgi_votes_for_reform = {
    NOT = { has_country_modifier = kgi_defiance }
    OR = {
        AND = { 1020 = { NOT = { check_variable = { which = kgi_reforms value = 1 } } }
            OR = { NOT = { num_of_cities = 4 } kgi_supporter = { LORD = $LORD$ } } }
        AND = { 1020 = { is_variable_equal = { which = kgi_reforms value = 1 } }
            NOT = { liberty_desire = 40 }
            OR = { treasury = 30 has_country_modifier = kgi_honoured } }
        AND = { 1020 = { is_variable_equal = { which = kgi_reforms value = 2 } }
            OR = { has_country_modifier = kgi_honoured NOT = { num_of_cities = 4 } has_opinion = { who = $LORD$ value = 100 } } }
        AND = { 1020 = { is_variable_equal = { which = kgi_reforms value = 3 } }
            NOT = { liberty_desire = 35 }
            OR = { has_country_modifier = kgi_honoured has_opinion = { who = $LORD$ value = 85 } } }
    }
}
# Country scope: the shogun. A tie or a minority needs an override only if there are voters.
kgi_reform_needs_override = {
    check_variable = { which = kgi_houses value = 1 }
    NOT = { check_variable = { which = kgi_balance value = 1 } }
}
# Diplomatic action scopes: ROOT = actor, FROM = recipient.
kgi_private_war = {
    is_subject_of_type = daimyo_vassal
    overlord = {
        kgi_court = yes
        FROM = { kgi_daimyo_of = { LORD = PREV } }
    }
}
kgi_proclamation_ready = {
    kgi_preparing_edict = yes
    owns_core_province = 1020
    owns_core_province = 1021
    controls = 1020
    controls = 1021
    stability = 1
    legitimacy = 70
    is_at_war = no
    prestige = 20
    dip_power = 75
    custom_trigger_tooltip = {
        tooltip = kgi_corecost_tt
        num_of_owned_provinces_with = {
            value = 12 region = japan_region NOT = { area = hokkaido_area }
            is_core = ROOT controlled_by = ROOT
        }
    }
    custom_trigger_tooltip = {
        tooltip = kgi_reach_tt
        check_variable = { which = kgi_reach value = 29 }
    }
    custom_trigger_tooltip = {
        tooltip = kgi_majority_tt
        OR = {
            NOT = { check_variable = { which = kgi_houses value = 3 } }
            check_variable = { which = kgi_support value = 3 }
        }
        check_variable = { which = kgi_sworn_margin value = 0 }
    }
}
kgi_internal_conflict = {
    any_subject_country = {
        is_subject_of_type = daimyo_vassal
        OR = {
            has_country_modifier = kgi_defiance
            any_war_enemy_country = { kgi_daimyo_of = { LORD = ROOT } }
        }
    }
}
''')
tr('kgi_majority_tt','国内大名が3家以上なら、少なくとも3家かつ全体の3分の2以上が支持。残り1～2家なら全家が支持。0家なら起請文は不要（現在 [Root.kgi_support.GetValue]／[Root.kgi_houses.GetValue] 家）。')
tr('kgi_reach_tt','幕府と起請文を守る大名が、北海道エリアを除く日本地方43州のうち29州以上を中核州として所有・支配（現在 [Root.kgi_reach.GetValue] 州）。')
tr('kgi_ban_tt','天下惣無事令により、同じ将軍に仕える大名同士は宣戦や戦争の威嚇を行えません。')
tr('kgi_corecost_tt','北海道エリアを除く日本地方に直轄の中核州を12州以上所有し、自ら支配している。')
tr('kgi_authority_label','公儀の権威')
# Fallback names for EU4-generated text. Save keys and GetValue expressions stay unchanged.
for variable, label in {
    'kgi_support': '起請文による支持家数',
    'kgi_houses': '国内大名の家数',
    'kgi_sworn_margin': '起請文の支持判定値',
    'kgi_reach': '幕府と支持大名が支配する中核州数',
    'kgi_votes': '次の改革への賛成家数',
    'kgi_balance': '改革の賛成家数と反対家数の差',
    'kgi_authority': '公儀の権威',
    'kgi_projects': '完了した普請の件数',
    'kgi_reforms': '施行済みの幕府改革の段階',
    'kgi_annual_cases': '今年の裁定による権威加算件数',
    'kgi_year_start': '年次集計時の公儀の権威',
    'kgi_year_delta': '年次集計後の権威の増減',
    'kgi_last_war': '直近の戦役の結果',
}.items():
    tr(variable, label)
write('common/scripted_effects/kgi_court.txt','''
# Kyoto stores the institution so its authority and reforms survive a change of dynasty.
kgi_change_authority = {
    if = { limit = { NOT = { has_province_flag = kgi_accounts_started } } kgi_open_year = yes }
    change_variable = { which = kgi_authority value = $AMOUNT$ }
    if = {
        limit = { check_variable = { which = kgi_authority value = 100 } }
        set_variable = { which = kgi_authority value = 100 }
    }
    else_if = {
        limit = { NOT = { check_variable = { which = kgi_authority value = 0 } } }
        set_variable = { which = kgi_authority value = 0 }
    }
    set_variable = { which = kgi_year_delta which = kgi_authority }
    subtract_variable = { which = kgi_year_delta which = kgi_year_start }
    owner = { if = { limit = { kgi_court = yes } kgi_sync_rank = yes } }
}
kgi_open_year = {
    set_province_flag = kgi_accounts_started
    set_variable = { which = kgi_year_start which = kgi_authority }
    set_variable = { which = kgi_year_delta value = 0 }
}
kgi_accept_ruling = {
    if = { limit = { NOT = { check_variable = { which = kgi_annual_cases value = 2 } } }
        change_variable = { which = kgi_annual_cases value = 1 }
        kgi_change_authority = { AMOUNT = 3 }
    }
}
kgi_count_support = {
    hidden_effect = {
        set_variable = { which = kgi_houses value = 0 }
        set_variable = { which = kgi_support value = 0 }
        set_variable = { which = kgi_sworn_margin value = 0 }
        set_variable = { which = kgi_reach value = 0 }
        set_variable = { which = kgi_votes value = 0 }
        set_variable = { which = kgi_balance value = 0 }
        every_subject_country = {
            limit = { kgi_domestic = yes }
            if = { limit = { kgi_votes_for_reform = { LORD = PREV } }
                PREV = { change_variable = { which = kgi_votes value = 1 } change_variable = { which = kgi_balance value = 1 } }
            }
            else = { PREV = { change_variable = { which = kgi_balance value = -1 } } }
            PREV = { change_variable = { which = kgi_houses value = 1 } }
            if = {
                limit = { kgi_sworn_house = { LORD = PREV } }
                PREV = {
                    change_variable = { which = kgi_support value = 1 }
                    change_variable = { which = kgi_sworn_margin value = 1 }
                }
            }
            # signed - 2 * unsigned >= 0 means at least two thirds have signed.
            else = { PREV = { change_variable = { which = kgi_sworn_margin value = -2 } } }
        }
        if = {
            limit = { kgi_preparing_edict = yes }
            japan_region = {
                limit = {
                    NOT = { area = hokkaido_area }
                    controlled_by = owner
                    is_core = owner
                    owner = { OR = { tag = ROOT kgi_sworn_house = { LORD = ROOT } } }
                }
                ROOT = { change_variable = { which = kgi_reach value = 1 } }
            }
        }
    }
}
kgi_record_oath = {
    # Current country = daimyo, ROOT = shogun.
    set_country_flag = kgi_guaranteed_@ROOT
    every_owned_province = { limit = { region = japan_region } set_province_flag = kgi_title_@ROOT }
    ROOT = { add_dip_power = -10 }
}
kgi_enact = {
    set_global_flag = kgi_edict
    add_prestige = -20
    add_dip_power = -75
    1020 = {
        set_variable = { which = kgi_authority value = 50 }
        set_variable = { which = kgi_projects value = 0 }
        set_variable = { which = kgi_reforms value = 0 }
        set_variable = { which = kgi_last_war value = 0 }
        kgi_close_term = yes
        kgi_open_year = yes
    }
    kgi_sync_rank = yes
    save_event_target_as = kgi_judge
    every_subject_country = {
        limit = { is_subject_of_type = daimyo_vassal }
        country_event = { id = kogi.2 }
        if = { limit = { is_at_war = yes } country_event = { id = kogi.25 } }
    }
    country_event = { id = kogi.3 }
}
''')
tr('kgi_unsigned_tt','この家はまだ幕府に起請文を提出していない。')
tr('kgi_oath_effect_tt','外交点を§R10§!消費し、この家の日本の所領を安堵して起請文を受け取る。')
tr('kgi_peace_notice','威信を20、外交点を75消費し、公儀の権威50で始まる。発布と同時に、海外の大名を含む全直属大名の間で宣戦と戦争の威嚇を禁じる。交戦中の両家には停戦を命じ、公儀評定と公儀の権威を解禁する。')
decision('kgi_issue_edict','天下惣無事令を発する','畿内を押さえ、全国に停戦を命じるだけの実力を得た将軍が発布できる。起請文による支持は [Root.kgi_support.GetValue]／[Root.kgi_houses.GetValue] 家。幕府と署名家が支配する中核州は [Root.kgi_reach.GetValue]／43 州。大名の外交画面で所領を安堵し、起請文を求められる。','kgi_preparing_edict = yes','kgi_proclamation_ready = yes','custom_tooltip = kgi_peace_notice hidden_effect = { kgi_count_support = yes if = { limit = { kgi_proclamation_ready = yes } kgi_enact = yes } }','1',True)
action('kgi_guarantee','所領を安堵し、起請文を求める','外交点10でこの家の所領を安堵し、惣無事令への支持を取り付ける。幕府への意見が＋100以上、独立欲求が25%未満の間、その家と支配する国内中核州を発布条件に算入する。','kgi_preparing_edict = yes FROM = { kgi_domestic = yes is_subject_of = ROOT }','dip_power = 10 FROM = { kgi_can_sign = yes }',described_effect('kgi_oath_effect_tt', 'FROM = { kgi_record_oath = yes } kgi_count_support = yes'))
event(2,'幕府より天下惣無事の布令','以後、所領の場所を問わず、同じ将軍に仕える大名同士の私戦を禁じる。国内大名は日本の境目争いを将軍に訴えられる。いずれの家も公儀の普請に志願できる。',[('布令を領内に伝えよ。','','',1)])
event(3,'天下惣無事令','将軍の名で天下惣無事令を布告した。これより国内外の直属大名同士の私戦を禁じる。公儀の権威は50。地図右下、ミニマップ左の金の軍配から公儀評定を開ける。評定では直属大名に国内外の普請を委ねられる。海外直轄領には幕府の直臣を派遣でき、国内大名がいなければ日本の直轄領も整えられる。',[('全国に布令を伝えよ。','','',1)])
panel_action('kgi_accounts','公儀の帳面を開く','公儀の権威 [1020.kgi_authority.GetValue]／100。完了した事業 [1020.kgi_projects.GetValue] 件、公布済みの改革 [1020.kgi_reforms.GetValue] 段階。','OR = { kgi_court = yes AND = { kgi_domestic = yes overlord = { kgi_court = yes } } }','always = yes','country_event = { id = kogi.4 }')
event(4,'公儀の帳面','権威　[1020.kgi_authority.GetValue]／100\\n完了した事業　[1020.kgi_projects.GetValue] 件\\n公布済みの改革　[1020.kgi_reforms.GetValue]／4\\n\\n直属大名同士の私戦や命令拒否のない年は権威＋2。対外戦争中も加算する。普請の恩賞を支払うと権威＋4。\\n将軍の代替わりは権威－10（武家諸法度の公布後は－5）。',[('帳面を閉じる。','','',1)])
# Preserve vanilla diplomatic hooks and effects; these two conditions use the same rule.
path = 'common/diplomatic_actions/00_diplomatic_actions.txt'
upstream = (base/path).read_text(encoding='cp1252')
ban = '\n\tcondition = {\n\t\ttooltip = kgi_ban_tt\n\t\tpotential = { kgi_private_war = yes }\n\t\tallow = { always = no }\n\t}\n'
for name in ['declarewar','threaten_war']:
    token='\n'+name+' = {'
    if token in upstream: upstream=upstream.replace(token,token+ban,1)
    else: upstream+='\n'+name+' = {'+ban+'}\n'
upstream=upstream.replace('on_war_declaration_effect = yes','on_war_declaration_effect = yes\n\t\tkgi_declaration = yes',1)
write(path,upstream)
# End the institution on conventional formation and explain the choice in the existing decisions.
path='decisions/JapaneseNation.txt'
upstream=(base/path).read_text(encoding='cp1252')
for key in ['unite_japan','united_japan']:
    pos=upstream.index('\n\t'+key+' = {')
    p=upstream.index('effect = {',pos)+len('effect = {')
    upstream=upstream[:p]+'''
            if = {
                limit = { has_global_flag = kgi_edict }
                custom_tooltip = kgi_end_tt
                clr_global_flag = kgi_edict
                hidden_effect = { kgi_clear_court_bonuses = yes }
                1020 = { clr_province_flag = kgi_council_date kgi_close_term = yes }
            }
'''+upstream[p:]
write(path,upstream)
tr('kgi_end_tt','日本建国により公儀の評定・私戦禁止・幕府改革は終了する。')

path='common/cb_types/00_cb_types.txt'
vanilla=(base/path).read_text(encoding='cp1252')
cb=vanilla.index('\ncb_sengoku = {')
where=vanilla.index('prerequisites = {',cb)+len('prerequisites = {')
write(path,vanilla[:where]+'\n\t\tNOT = { kgi_private_war = yes }'+vanilla[where:])
