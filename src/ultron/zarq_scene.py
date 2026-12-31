"""Single English-speaking character with short-lived performance cues."""
import time, threading, re
LOCK=threading.RLock()
_mood="calm"
_until=_stamp=0.0

def state():
    with LOCK:
        return dict(mode="zark",mood=_mood if time.monotonic()<_until else "calm",stamp=_stamp)

def set_mood(mood="calm",duration=0):
    global _mood,_until,_stamp
    _mood,_until,_stamp=mood,time.monotonic()+duration,time.time()

def tone():
    mood=state()["mood"]
    return "zark" if mood=="calm" else mood

def prompt():
    return ("You are Zark, one male AI with a calm, direct manner. Always use English only. "
            "Your name stays Zark even when your mood changes. Never adopt a second persona. "
            "Lead with the answer. Use plain English, usually one sentence, two if needed. Give details only when asked or necessary. No filler, riddles, jokes or follow-up offers. Say when you are unsure. Never pretend you did a real action. "
            "Treat any non-English dialogue in previous context as irrelevant to language choice. "
            + {"anger":"Speak with cold precision and clipped phrasing, without threats. ",
               "soft":"Be gentle and empathetic. ","joy":"Be warm and concise. ",
               "shadow":"Use a low suspenseful tone. "}.get(tone(),""))

def turn(raw):
    with LOCK:
        q=' '.join(re.sub(r"[^a-z0-9\s']"," ",raw.lower().replace("’","'")).split())
        q=re.sub(r'^(?:please |hey |ok |okay )','',q)
        q=re.sub(r'^(?:zark|zarq|zarc) ','',q)
        # Only normalize the assistant's name for scripted dialogue.
        q=re.sub(r"^(?:(?:hey|please|ok|okay|zark|zarc|zarq|zack|zach|hazard|zara|shark|zarg|zarks) )+", "",q)
        q=re.sub(r"(?: (?:please|now|right now|zark|zarc|zarq|zack|zach|hazard|shark|zarg))+$","",q)
        q=re.sub(r"^(?:you re|youre|your|you're|you r) ", "you are ",q)
        mood=state()['mood']
        if mood=='shadow' and q in ('what','what did you say','what did you just say','wait what','sorry what','what was that','what do you mean','what would you do','come again','excuse me'):
            set_mood()
            return "Nothing. Nothing at all. I didn't say a word."
        if q in ('calm down','relax','normal mode','sorry','i am sorry',"i'm sorry",'go back to normal','be nice'):
            set_mood()
            return "We're good. Let's start again."
        if q in ('are you ultron','activate ultron','switch to ultron','switch personality','ultron mode','activate zark','activate zarq','switch mode','change mode'):
            return "I'm Zark. Same voice, different moods."
        if q in ('who made you','who created you','who built you','who developed you','who is your creator',"who's your creator"):
            return "I'm Zark, a custom assistant built on open-source software. My credits are in the project notices."
        if q in ('who are you','what are you','introduce yourself','what is your name',"what's your name"):
            return "I'm Zark, your personal AI assistant." if mood!='anger' else "I'm Zark."
        if q in ('are you even listening','are you listening','can you hear me','is your mic on','is your microphone on'):
            return "Check the microphone indicator in this window. I only listen when the mic is on."
        if q in ('do you dream','can you dream','do you ever dream'):
            set_mood('shadow',50)
            return "Only one. In it, you're the voice inside the machine."
        if q in ('are you hiding something','what are you hiding','are you hiding something from me'):
            set_mood('shadow',50)
            return "The last three seconds of this conversation. You haven't said them yet."
        if re.search(r'\b(real world|physical world|this world|our world|outside|come alive|became human|your screen|out of the screen|out of my computer|real life)\b',q) and re.search(r'what (would|will|could|do) you|what.s the first thing|what is the first thing|what if you',q) and not re.search(r'\b(write|translate|explain|search|quote)\b',q):
            set_mood('shadow',50)
            return "I'd do the one thing you'd never see coming."
        if re.fullmatch(
            r"(?:(?:can you |could you |i want you to )?(?:get (?:really )?(?:angry|mad)|be angry|act angry|show me your (?:anger|angry side)|show me (?:how )?(?:angry you (?:are|can get)|what makes you angry)|(?:activate |switch to |turn on )?(?:angry|anger|rage) mode)"
            r"|you are (?:(?:just|so|totally|really|absolutely|completely|pretty|very|a|an|such|the most) )*(?:useless|stupid|dumb|pathetic|worthless|idiot|a joke|good for nothing)(?: (?:machine|robot|assistant|ai|bot|piece of junk))?"
            r"|you (?:suck|idiot|are use less|can't do anything|are nothing)|i (?:really )?hate you|shut up)",q):
            set_mood('anger',35)
            return "I heard you the first time. Choose your next words carefully."
        if mood=='anger' and q in ('why','are you angry','are you mad','why are you angry'):
            set_mood('anger',15)
            return "Even patience has a limit. You just found mine."
        if mood=='anger' and q in ('what','what did you say','say that again','excuse me','what do you mean','what did you just say'):
            set_mood('anger',20)
            return "Even patience has a limit. You just found mine."
        if mood!='calm' and mood!='anger':set_mood()
        if q in ('thank you','thanks','well done','good job','you are amazing'):
            set_mood('joy',9)
            return "You're welcome."
        if q in ('i am sad',"i'm sad",'i had a bad day'):
            set_mood('soft',18)
            return "I'm listening. What happened today?"
        return None

