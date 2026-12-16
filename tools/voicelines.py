"""voicelines.py: English for the match voice clips (files/XXXnnn.PCM), by clip number and character.
Tier A = real lines worth subtitling, B = short exclamations (optional), - = card calls / grunts (no subtitle).
Writes script_en/VOICE.tsv (clip, character, tier, situation, english)."""
import os
CH = ['CTS', 'HJL', 'JIN', 'MIS', 'SER', 'SON', 'SYI', 'TER', 'TKM', 'URR', 'YUR']
SITU = {0: ('A', 'match start'), 1: ('A', 'match start (2)'), 2: ('-', 'calls UNO'), 4: ('-', 'plays a card (grunt)'),
        5: ('-', 'thinking'), 6: ('-', 'Draw 2'), 7: ('B', 'plays a card'), 8: ('-', 'Finish!'), 9: ('-', 'Wild'),
        10: ('-', 'Draw 4'), 11: ('-', 'Red'), 12: ('-', 'Green'), 13: ('-', 'Blue'), 14: ('-', 'Yellow'),
        15: ('-', 'Reverse'), 16: ('-', 'Skip'), 17: ('A', 'plays a card on someone'), 18: ('A', 'plays a card on someone (2)'),
        19: ('B', 'UNO check'), 20: ('B', 'Challenge'), 21: ('A', 'challenge succeeds'), 22: ('A', 'survives a challenge'),
        23: ('A', 'own challenge fails'), 24: ('A', 'caught out'), 25: ('A', 'about to go out'), 26: ('A', 'wins'),
        27: ('B', 'hit by a card'), 28: ('B', 'hit by a card (2)'), 29: ('B', 'hit by a card (3)'), 30: ('B', 'hit by a card (4)'),
        31: ('A', 'greeting on the map'), 32: ('A', 'greeting on the map (2)'), 33: ('A', 'send-off'), 34: ('A', 'send-off (2)')}
# None = grunt/scream/unclear: no subtitle
EN = {
 0: ["Well then, are you ready?", "Please enjoy yourself.", "Here I go, here I go, here I go!", "It's starting!", "Is everyone ready?",
     "Shall we savor this moment?", "I'm taking this all the way!", "I'm gonna do my best!", "I won't go easy on you.",
     "Teacher will take good care of you.", "Yo! Alright, let's do this!"],
 1: ["The real game starts now.", "Um, I'll begin, then.", "I'll win!", "Okay, here goes!", "Can I win this one too?",
     "The curtain rises on a lovely show.", "First place is mine!", "Let's hurry up and start!", "Let me show you my strategy.",
     "Are you ready?", "Alright, full throttle!"],
 7: ["Sorry!", "Excuse me.", None, "This one!", "There!", "How about this?", "Take that!", None, "Here goes.",
     "I'll drive you wild.", None],
 17: ["How about this?", "I'm sorry!", None, "Here you go!", "Um, this one.", "This suits you perfectly.", "Here I go!",
      "I'll play it!", "This one, I think.", "Accept it gratefully.", "How's that?"],
 18: ["Here I come!", "It's all I've got.", None, "Eat this!", "Sorry, but here.", "I dedicate this card to you.",
      "Let's settle it with this!", "Don't get mad, okay?", "Can't be helped.", "I'll play with you.", "Go!"],
 19: ["Gotcha, UNO check!", "Um... UNO check.", "Check!", "Been waiting for this! UNO check!", "That's an UNO check.",
      "UNO check.", "Whoa! That's an UNO check!", "Check, check!", "Hey, UNO check.", "Naughty. UNO check!", "Gotcha, UNO check!"],
 20: ["Alright, challenge!", "Sorry, I challenge.", "Challenge!", "Challenge!", "I'll challenge.", "A challenge, to your lovely eyes.",
      "Here goes! Challenge!", "I'm gonna challenge!", "I'll challenge that.", "Bad child. I challenge.", "No backing down. Challenge!"],
 21: ["Mm-hm, just as I expected.", "Thank goodness.", None, "Yep, nailed it!", "Even I can do it.", "Heh, too easy.",
      "Alright, that's mine!", "Yay!", "Naturally I knew.", "You've been far too naughty.", "Of course."],
 22: ["Still too naive.", "That was scary.", None, "Hehe, lucky!", "Phew, saved.", "A foolish ending.", "Heh! Too bad!",
      "Wahoo!", "You guessed wrong.", "Hehe, poor thing.", "Hehe, too bad."],
 23: ["Eeeh?!", "No!", None, None, "I messed up.", "What a thing to happen.", "Dang it!", "Aww, so mean!", "M-my theory...",
      "Teacher's in a pickle.", "No way!"],
 24: ["Figures it didn't work.", "No!", None, None, "It didn't work after all.", "Oh, God.", None, "I got found out!",
      "A t-tactical error.", "Don't be mean!", "You got me!"],
 25: ["Sorry to keep you! Now, let's settle this!", "Just a little more.", "Chesto!", "Okay, I'm going out!", "Here I go.",
      "My time has begun.", "Come and get me!", "Hmph! I won't lose!", "Victory will be mine.", "I'm ready anytime.",
      "There, this game's mine!"],
 26: ["You're ten years too early to beat me.", "I'm so happy!", "All things are fleeting.", "I win!", "I... won.",
      "Victory is always beautiful.", "Yes!", "That was fun!", "A victory of the intellect! Hahaha!",
      "Now, it's bedtime for children.", "Woohoo! Hehe, the best!"],
 27: ["Hey!", None, None, "Mean!", "No way...", "How cold.", "Ouch!", "No way!", "Th-this is nothing.", None, "Yikes!"],
 28: ["Oh no!", "Stop!", None, "You're bullying me!", "Stop it.", "Wh-what?!", "No fair!", "So mean!", "You're kidding!?",
      "How cruel.", "W-wait, time out!"],
 29: ["Eeeh?!", "Please forgive me.", None, "Hey, wait a sec!", "No!", "How dare you, to me!", "The worst!", "Don't be mean!",
      "What the heck is that!", "Stop it.", "Stupid, stupid, stop it!"],
 30: ["Not bad.", None, None, "Boo, boo!", "Um...", "Boring.", "Hey, hey!", None, "Dirty trick.", "Oh my.", "Huh?"],
 31: ["So you came.", "Ah, Uno!", "Yo!", "Yoo-hoo, Shun!", "Hello.", "Well, well.", None, "Hi!", "Hah, so you came.",
      "Welcome.", "Yo!"],
 32: ["Oh, Uno.", "Hello.", None, "Hi!", "Hey, Uno.", "We meet again.", None, None, "You!", "Hehe, over here.", "Yo!"],
 33: ["Good luck!", "Please be careful.", None, "Good luck!", None, None, None, "Mr. Uno!", "Hey.", None, None],
 34: [None, None, None, None, None, None, None, "Yay! It's Mr. Uno!", "I'm counting on you.", None, None],
}
def rows():
    have = {f[:6] for f in os.listdir('files') if f.endswith('.PCM')}
    for k, (tier, situ) in SITU.items():
        for i, c in enumerate(CH):
            if '%s%03d' % (c, k) not in have: continue
            t = EN.get(k, [None]*11)[i]
            yield k, c, tier if t else '-', situ, t or ''
if __name__ == '__main__':
    out = open('script_en/VOICE.tsv', 'w', encoding='utf-8', newline='\n')
    out.write('clip\tchar\ttier\tsituation\tenglish\n')
    n = {'A': 0, 'B': 0, '-': 0}
    for r in rows():
        out.write('%02d\t%s\t%s\t%s\t%s\n' % r); n[r[2]] += 1
    print(n)
