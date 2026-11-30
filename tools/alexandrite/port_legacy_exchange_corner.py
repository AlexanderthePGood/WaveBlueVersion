#!/usr/bin/env python3
"""Rebuild the Battle Frontier Exchange Service Corner script on expansion's version
with Emerald Legacy's changes: lower BP prices, Rare Candy (vitamin clerk), Metal Coat
(hold item clerk) and the new berry clerk.  usage: port_legacy_exchange_corner.py LEGACY
"""
import re, subprocess, sys
L = open(sys.argv[1] + '/data/maps/BattleFrontier_ExchangeServiceCorner/scripts.inc').read()
OUT = 'data/maps/BattleFrontier_ExchangeServiceCorner/scripts.inc'
price = {i: int(p) for p, i in re.findall(r'setvar VAR_0x8008, (\d+)\n\tsetvar VAR_0x8009, (\w+)', L)}
H = subprocess.check_output(['git', 'show', '7b4344c7e:' + OUT]).decode()
H = re.sub(r'setitemandprice (\w+), (\d+)', lambda m: 'setitemandprice %s, %d' % (m.group(1), price.get(m.group(1), int(m.group(2)))), H)
P = 'BattleFrontier_ExchangeServiceCorner_EventScript_'
H = H.replace('\tgoto_if_eq VAR_TEMP_2, EXCHANGE_CORNER_VITAMIN_CLERK, %sChooseVitamin\n\tgoto %sChooseHoldItem\n' % (P, P),
              '\tgoto_if_eq VAR_TEMP_2, EXCHANGE_CORNER_VITAMIN_CLERK, %sChooseVitamin\n\tgoto_if_eq VAR_TEMP_2, EXCHANGE_CORNER_HOLD_ITEM_CLERK, %sChooseHoldItem\n\tgoto %sChooseBerry\n' % (P, P, P))
assert H.count('ChooseBerry') == 2
H = H.replace('\tcase 5, %sHPUp\n\tcase 6, %sClerkGoodbye\n' % (P, P), '\tcase 5, %sHPUp\n\tcase 6, %sRareCandy\n\tcase 7, %sClerkGoodbye\n' % (P, P, P))
H = H.replace('%sHPUp::\n\tsetitemandprice ITEM_HP_UP, 1\n\tgoto %sPurchaseVitamin\n' % (P, P),
              '%sHPUp::\n\tsetitemandprice ITEM_HP_UP, 1\n\tgoto %sPurchaseVitamin\n\n%sRareCandy::\n\tsetitemandprice ITEM_RARE_CANDY, %d\n\tgoto %sPurchaseVitamin\n' % (P, P, P, price['ITEM_RARE_CANDY'], P))
m = re.search(r'\tcase (\d+), %sScopeLens\n\tcase (\d+), %sClerkGoodbye\n' % (P, P), H); n = int(m.group(1))
H = H.replace(m.group(0), '\tcase %d, %sScopeLens\n\tcase %d, %sMetalCoat\n\tcase %d, %sClerkGoodbye\n' % (n, P, n + 1, P, n + 2, P))
m = re.search(r'(%sScopeLens::\n\tsetitemandprice ITEM_SCOPE_LENS, \d+\n\tgoto (%s\w+)\n)' % (P, P), H)
H = H.replace(m.group(1), m.group(1) + '\n%sMetalCoat::\n\tsetitemandprice ITEM_METAL_COAT, %d\n\tgoto %s\n' % (P, price['ITEM_METAL_COAT'], m.group(2)))
berries = ['Liechi', 'Ganlon', 'Salac', 'Petaya', 'Apicot', 'Pomeg', 'Kelpsy', 'Qualot', 'Hondew', 'Grepa', 'Tamato']
s = '%sBerryClerk::\n\tlock\n\tfaceplayer\n\tsetvar VAR_TEMP_2, EXCHANGE_CORNER_BERRY_CLERK\n\tcall %sClerkWelcome\n\tgoto %sChooseBerry\n\tend\n\n' % (P, P, P)
s += '%sChooseBerry::\n\tsetvar VAR_0x8004, SCROLL_MULTI_BF_EXCHANGE_CORNER_BERRY_VENDOR\n\tspecial ShowFrontierExchangeCornerItemIconWindow\n\tspecial ShowScrollableMultichoice\n\tspecial CloseFrontierExchangeCornerItemIconWindow\n\tswitch VAR_RESULT\n' % P
for i, b in enumerate(berries): s += '\tcase %d, %s%s\n' % (i, P, b)
s += '\tcase %d, %sClerkGoodbye\n\tcase MULTI_B_PRESSED, %sClerkGoodbye\n\tend\n\n' % (len(berries), P, P)
s += '%sPurchaseBerry::\n\tbufferitemname STR_VAR_1, VAR_0x8009\n\tmsgbox BattleFrontier_ExchangeServiceCorner_Text_ConfirmPurchase, MSGBOX_YESNO\n\tgoto_if_eq VAR_RESULT, NO, %sChooseBerry\n\tgoto %sTryPurchasePrize\n\tend\n' % (P, P, P)
for b in berries:
    it = 'ITEM_%s_BERRY' % b.upper()
    s += '\n%s%s::\n\tsetitemandprice %s, %d\n\tgoto %sPurchaseBerry\n' % (P, b, it, price[it], P)
k = H.index('\nBattleFrontier_ExchangeServiceCorner_Text_') + 1
H = H[:k] + s + '\n' + H[k:]
for name in re.findall(r'^(BattleFrontier_ExchangeServiceCorner_Text_(?:%s|RareCandy|MetalCoat)Desc)::' % '|'.join(berries), L, re.M):
    blk = re.search(r'^%s::\n(?:[ \t]+\.string[^\n]*\n)+' % name, L, re.M).group(0)
    if name + ':' not in H: H = H.rstrip('\n') + '\n\n' + blk.replace('    .string', '\t.string')
open(OUT, 'w').write(H)
print('prices', len(price))
