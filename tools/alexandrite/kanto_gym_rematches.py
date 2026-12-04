#!/usr/bin/env python3
"""Alexandrite FireRed: wire Kanto gym leader rematches into the eight FRLG gym scripts.

Idempotent. For each leader it
  * puts `vsseeker_rematchid` first in the leader's script, so the VS Seeker knows who they are,
  * branches to a rematch script when the VS Seeker has made the leader want a rematch,
  * adds the one-time prize for beating the leader's 2nd rematch (Legacy's rematch prizes),
  * adds the rematch texts.
Run from the repo root:  python3 tools/alexandrite/kanto_gym_rematches.py
"""
import re
import sys

MARK = '@ Alexandrite FireRed: Kanto gym rematch'

# map dir, script prefix, leader script label suffix, trainer constant, prize flag suffix,
# prize (item, count) or ('EGG', species), texts
LEADERS = [
    dict(map='PewterCity_Gym_Frlg', pre='PewterCity_Gym', name='Brock', trainer='TRAINER_LEADER_BROCK',
         flag='FLAG_GOT_BROCK_REMATCH_PRIZE', prize=('ITEM_OLD_AMBER', 1),
         pre_text=["You're back. Good.", "My rocks have been training as", "hard as they are.\\p",
                   "Let's see whose will is", "tougher now!"],
         defeat=["Your grit beats", "my rocks again!"],
         post=["A stone is shaped by every", "blow it takes.\\p", "I'll be harder still when you", "come back."],
         prize_text=["You've earned something old and", "rock hard. A fossil I dug up", "myself. Take it."]),
    dict(map='CeruleanCity_Gym_Frlg', pre='CeruleanCity_Gym', name='Misty', trainer='TRAINER_LEADER_MISTY',
         flag='FLAG_GOT_MISTY_REMATCH_PRIZE', prize=('ITEM_DRAGON_SCALE', 1),
         pre_text=["Hey, you! My water POKéMON", "have been itching for a rematch.\\p",
                   "Ready to get soaked?"],
         defeat=["Ugh! Washed out", "again!"],
         post=["Next time the tide's turning", "my way. Count on it!"],
         prize_text=["Fine, you win this round.", "Here, I found this scale at the", "bottom of the gym pool."]),
    dict(map='VermilionCity_Gym_Frlg', pre='VermilionCity_Gym', name='LtSurge', trainer='TRAINER_LEADER_LT_SURGE',
         flag='FLAG_GOT_LT_SURGE_REMATCH_PRIZE', prize=('ITEM_UP_GRADE', 1),
         pre_text=["Hey, kid! Back for another", "jolt?\\p", "My unit's been drilling day and", "night. Brace yourself!"],
         defeat=["Whoa! You're the real", "deal, kid!"],
         post=["Electric POKéMON never quit.", "Neither do I!"],
         prize_text=["Ha! A soldier who beats me", "gets gear. Take this", "UP-GRADE, kid!"]),
    dict(map='CeladonCity_Gym_Frlg', pre='CeladonCity_Gym', name='Erika', trainer='TRAINER_LEADER_ERIKA',
         flag='FLAG_GOT_ERIKA_REMATCH_PRIZE', prize=('EGG', 'SPECIES_TOGEPI'),
         pre_text=["Oh, welcome back.", "My garden has bloomed so", "beautifully since your visit.\\p",
                   "Shall we battle among the", "flowers once more?"],
         defeat=["Oh my...", "You are splendid."],
         post=["A garden needs patience.", "I will tend mine, and wait for", "you."],
         prize_text=["Please, take this EGG.", "I found it among my flowers.", "I'm sure you'll raise it well."]),
    dict(map='FuchsiaCity_Gym_Frlg', pre='FuchsiaCity_Gym', name='Koga', trainer='TRAINER_LEADER_KOGA',
         flag='FLAG_GOT_KOGA_REMATCH_PRIZE', prize=('ITEM_LUCKY_EGG', 1),
         pre_text=["Fwahahaha! You return to face", "the ninja's art.\\p",
                   "My poisons have grown more", "potent. Prepare yourself!"],
         defeat=["Humph!", "You are a true master."],
         post=["A ninja trains in shadow.", "I shall return stronger."],
         prize_text=["You have earned this, a secret", "of my clan. It hastens the", "growth of POKéMON."]),
    dict(map='SaffronCity_Gym_Frlg', pre='SaffronCity_Gym', name='Sabrina', trainer='TRAINER_LEADER_SABRINA',
         flag='FLAG_GOT_SABRINA_REMATCH_PRIZE', prize=('ITEM_KINGS_ROCK', 1),
         pre_text=["I knew you would come.", "I foresaw this battle.\\p",
                   "But I did not foresee", "who would win."],
         defeat=["So this was", "the future..."],
         post=["Even my visions bend to your", "will. How interesting."],
         prize_text=["Take this KING'S ROCK.", "I saw you holding it in my", "vision."]),
    dict(map='CinnabarIsland_Gym_Frlg', pre='CinnabarIsland_Gym', name='Blaine', trainer='TRAINER_LEADER_BLAINE',
         flag='FLAG_GOT_BLAINE_REMATCH_PRIZE', prize=('ITEM_SACRED_ASH', 5),
         pre_text=["Hah! Back for another quiz?", "This time there's only one", "question.\\p",
                   "Can you stand the heat?"],
         defeat=["I've burned out!", "Correct answer!"],
         post=["My fire never goes out.", "Come back and feel it again!"],
         prize_text=["Hah! Here's your prize. Ash", "from a sacred flame. It revives", "a whole team!"]),
    dict(map='ViridianCity_Gym_Frlg', pre='ViridianCity_Gym', name='Giovanni', trainer='TRAINER_LEADER_GIOVANNI',
         flag='FLAG_GOT_GIOVANNI_REMATCH_PRIZE', prize=('ITEM_BRICK_PIECE', 1),
         pre_text=["So, you've come.", "I left this gym to train alone,", "and now I've returned.\\p",
                   "Show me again what beat", "me before!"],
         defeat=["Once again...", "You prevail."],
         post=["I still have much to learn.", "So do you. Come back."],
         prize_text=["A piece of the old ROCKET", "hideout. Keep it to remember", "what you ended."]),
]


def text_block(label, lines):
    # First break in a box is \n, later ones scroll with \l; a line ending in \p starts a new box.
    out = [label + '::']
    row = 0
    for i, l in enumerate(lines):
        if i == len(lines) - 1:
            out.append('\t.string "%s$"' % l)
        elif l.endswith('\\p'):
            out.append('\t.string "%s"' % l)
            row = 0
            continue
        else:
            out.append('\t.string "%s%s"' % (l, '\\n' if row == 0 else '\\l'))
        row += 1
    return '\n'.join(out) + '\n'


def build_block(L):
    p, n, tr = L['pre'], L['name'], L['trainer']
    out = ['', MARK + 's (VS Seeker). Generated by tools/alexandrite/kanto_gym_rematches.py']
    out.append('%s_EventScript_%sRematch::' % (p, n))
    out.append('\ttrainerbattle_rematch_double_continue %s, %s_Text_%sPreRematch, %s_Text_%sRematchDefeat, %s_Text_%sRematchNeedTwoMons'
               % (tr, p, n, p, n, p, n))
    out.append('\tcall %s_EventScript_%sTryRematchPrize' % (p, n))
    out.append('\tmsgbox %s_Text_%sPostRematch' % (p, n))
    out.append('\trelease')
    out.append('\tend')
    out.append('')
    out.append('%s_EventScript_%sTryRematchPrize::' % (p, n))
    out.append('\tgoto_if_set %s, %s_EventScript_%sRematchPrizeEnd' % (L['flag'], p, n))
    out.append('\tsetvar VAR_0x8004, %s' % tr)
    out.append('\tspecialvar VAR_RESULT, HasBeatenKantoLeader2ndRematch')
    out.append('\tgoto_if_eq VAR_RESULT, FALSE, %s_EventScript_%sRematchPrizeEnd' % (p, n))
    out.append('\tmsgbox %s_Text_%sRematchPrize' % (p, n))
    kind, val = L['prize']
    if kind == 'EGG':
        out.append('\tgetpartysize')
        out.append('\tgoto_if_eq VAR_RESULT, PARTY_SIZE, %s_EventScript_%sRematchPrizeNoRoom' % (p, n))
        out.append('\tgiveegg %s' % val)
        out.append('\tplayfanfare MUS_LEVEL_UP')
        out.append('\tmessage %s_Text_%sReceivedEgg' % (p, n))
        out.append('\twaitfanfare')
        out.append('\twaitmessage')
        out.append('\twaitbuttonpress')
    else:
        out.append('\tcheckitemspace %s, %d' % (kind, val))
        out.append('\tgoto_if_eq VAR_RESULT, FALSE, %s_EventScript_%sRematchPrizeNoRoom' % (p, n))
        out.append('\tgiveitem %s, %d' % (kind, val))
    out.append('\tsetflag %s' % L['flag'])
    out.append('%s_EventScript_%sRematchPrizeEnd::' % (p, n))
    out.append('\treturn')
    out.append('')
    out.append('%s_EventScript_%sRematchPrizeNoRoom::' % (p, n))
    out.append('\tmsgbox %s_Text_%sRematchPrizeNoRoom' % (p, n))
    out.append('\treturn')
    out.append('')
    out.append(text_block('%s_Text_%sPreRematch' % (p, n), L['pre_text']))
    out.append(text_block('%s_Text_%sRematchDefeat' % (p, n), L['defeat']))
    out.append(text_block('%s_Text_%sPostRematch' % (p, n), L['post']))
    out.append(text_block('%s_Text_%sRematchNeedTwoMons' % (p, n),
                          ["I battle with two POKéMON at", "once now. Come back when you", "have two who can fight!"]))
    out.append(text_block('%s_Text_%sRematchPrize' % (p, n), L['prize_text']))
    if kind == 'EGG':
        out.append(text_block('%s_Text_%sRematchPrizeNoRoom' % (p, n),
                              ["Oh, your party is full.", "Please make room for the EGG", "and come back."]))
        out.append(text_block('%s_Text_%sReceivedEgg' % (p, n), ["{PLAYER} received the EGG!"]))
    else:
        out.append(text_block('%s_Text_%sRematchPrizeNoRoom' % (p, n),
                              ["Your BAG is full.", "Make room and come back for it."]))
    return '\n'.join(out)


def patch(L):
    path = 'data/maps/%s/scripts.inc' % L['map']
    t = open(path).read()
    if MARK in t:
        print('already patched', path)
        return
    p, n, tr = L['pre'], L['name'], L['trainer']
    label = '%s_EventScript_%s::\n' % (p, n)
    assert label in t, label
    t = t.replace(label, label + '\tvsseeker_rematchid %s\n' % tr, 1)
    m = re.search(r'\n(\ttrainerbattle_single %s,[^\n]*\n)' % tr, t)
    assert m, tr
    branch = ('\tspecialvar VAR_RESULT, ShouldTryRematchBattle\n'
              '\tgoto_if_eq VAR_RESULT, TRUE, %s_EventScript_%sRematch\n'
              '\tcall %s_EventScript_%sTryRematchPrize\n' % (p, n, p, n))
    t = t[:m.end()] + branch + t[m.end():]
    t = t.rstrip('\n') + '\n' + build_block(L) + '\n'
    open(path, 'w').write(t)
    print('patched', path)


def patch_giovanni():
    # Giovanni stays in the gym after the Hall of Fame (he returns there, as Juan does in Legacy).
    path = 'data/maps/ViridianCity_Gym_Frlg/scripts.inc'
    t = open(path).read()
    old = '\tmsgbox ViridianCity_Gym_Text_GiovanniPostBattle\n\tclosemessage\n\tfadescreen FADE_TO_BLACK\n'
    new = ('\tmsgbox ViridianCity_Gym_Text_GiovanniPostBattle\n\tclosemessage\n'
           '\tgoto_if_set FLAG_SYS_GAME_CLEAR, ViridianCity_Gym_EventScript_GiovanniStays\n'
           '\tfadescreen FADE_TO_BLACK\n')
    if 'GiovanniStays' not in t:
        assert old in t
        t = t.replace(old, new, 1)
        t = t.rstrip('\n') + ('\n\nViridianCity_Gym_EventScript_GiovanniStays::\n\trelease\n\tend\n')
        open(path, 'w').write(t)
    path = 'data/scripts/hall_of_fame_frlg.inc'
    t = open(path).read()
    if 'FLAG_HIDE_VIRIDIAN_GIOVANNI' not in t:
        old = 'EventScript_SetDefeatedEliteFourFlagsVars::\n'
        t = t.replace(old, old + '\tclearflag FLAG_HIDE_VIRIDIAN_GIOVANNI @ Alexandrite FireRed: Giovanni returns to his gym for rematches\n', 1)
        open(path, 'w').write(t)


if __name__ == '__main__':
    for L in LEADERS:
        patch(L)
    patch_giovanni()
