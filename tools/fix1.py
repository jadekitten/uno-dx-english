import io,sys
R={
('ENDING',12):"Are you ready for the Nationals? I got to enjoy a big tournament",
('EVENT',227):"Are you ready for the Nationals? I got to enjoy a big tournament",
('EVENT',0):"Ufufu. So you came, Shun'ichi♥ Shall we play some UNO now?",
('EVENT',2):"Oh, what? It's EVENING now. A lady dresses for evening♥",
('EVENT',20):"We can't get in. That jerk Takami's up to something weird again.",
('EVENT',30):"Huh?! The boy's uniform is Yura! And the sailor suit is... Sera?!",
('EVENT',83):"Naive! Alone, and dressed up so nicely... It must be a \"man\"!!",
('EVENT',98):"Obviously! First, I'll win the high school UNO Nationals,",
('EVENT',100):"then someday win the world tournament and become \"UNO KING\"!",
('EVENT',150):"It's fine, it's fine. This is a man's job! Leave it to him.",
('EVENT',159):"I-I am Sho Kagura. Hobby: martial arts. Favorite game: U... UNO.",
('EVENT',163):"Who knew the unbeaten martial artist chief had a weakness?",
('EVENT',165):"You're always with the council president! Talk to more girls!",
('EVENT',170):"I am a third-year and student council president. Shion Tonomiya.",
('EVENT',179):"What a pity. Sadly, I have never found anything called a game",
('EVENT',185):"I was bad today, but I'll make it up at the next meeting♥",
('EVENT',187):"And the winner is... our host, Council President Shion Tonomiya!!",
('EVENT',211):"Come to think of it, I fought UNO in every corner of this school!!",
('STAGE1',16):"That's kinda embarrassing~ You said it with a straight face.",
('STAGE1',22):"Whoa! (Who's this old guy?) I-I'm the UNO Club ace, Shun'ichi Uno!",
('STAGE1',97):"Today you've been summoned by the council president! To his office!",
('STAGE3',2):"Terumi's not an elementary kid! I'm a middle school third-year!",
('STAGE3',39):"Sorry, sorry. It was meant to be club work, but I just had fun.",
('STAGE3',86):"They don't call it the \"No.1 card game\" for nothing. Who'd hate it?",
('STAGE3',97):"There's always a slacker in the nurse's office! Oh... that flashy lady...",
('STAGE3',160):"Takami, you're weirdly hung up on the president... Eh, to each his own.",
('STAGE4',7):"Sometimes you get carried away! Let's practice for the tournament.",
('STAGE4',14):"However good you are in practice, it's pointless if you blow it.",
('STAGE4',20):"Wait, you're running it, President. So you like UNO now?",
('STAGE4',23):"Never mind. What's your goal? Prize money? Hawaii?",
('STAGE4',84):"She's here, but nervous about the prize. She bites if you talk to her.",
('STAGE4',101):"You shine when it counts. I'll praise you today. Congrats.",
('STAGE4',123):"Hmph, I expect nothing of you. As long as Chitose gets me...♥",
('STAGE4',126):"Of course, I'm going for \"Hawaii\"! Waikiki's waves are calling♥",
('STAGE4',139):"Misa, you're really going for the win. But I won't lose!!",
('STAGE5',2):"Listen! Takami's a wreck, the president's not in the club room...",
('STAGE5',42):"Have you seen our president? I'm looking, but who knows where...",
('STAGE5',87):"It's America! And she's studying abroad for half a year!!",
('STAGE5',123):"Ah, Shun-chan, you're using my pure heart to get something again.",
('STAGE5',148):"I hear you're going to America, but what about UNO! As Miss Iitsuneno,",
('STAGE5',157):"Being called \"beautiful\" makes me happy, and I want to see America, but...",
('STAGE5',161):"Don't worry. Till you're back, we'll keep the club going strong!",
('STAGE5',173):"How rude. I'm a teacher, a TEA-CHER. I work in classrooms♥",
('STAGE5',175):"Is that how you ask a lady a favor? Boys like that need educating.",
('STAGE6',3):"A beautiful rule banning all games, which are pointless in school life.",
('STAGE6',30):"Takami. Hey, what's wrong? You're usually snide. Now you're a saint.",
('STAGE6',41):"Takami, you're a new man. If the president saw, she'd... Oops?",
('STAGE6',42):"President? ...Mutter... Ch-ch-chi, chito... Chitose... Chitose...",
('STAGE6',75):"Let me finish! The council president plans to rewrite school rules.",
('STAGE6',97):"The council dislikes our free school spirit and wants strict rules...",
('STAGE6',124):"The council president is working in the council room. Go now!",
}
files={}
for (f,i),t in R.items(): files.setdefault(f,{})[i]=t
for f,d in files.items():
    p='script_en/%s.txt'%f
    L=io.open(p,encoding='utf-8').read().splitlines()
    out=[]
    for l in L:
        k,t=l.split('\t',1)
        out.append('%s\t%s'%(k,d.get(int(k),t)))
    io.open(p,'w',encoding='utf-8',newline='\n').write('\n'.join(out)+'\n')
