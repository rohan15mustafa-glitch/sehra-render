"""JAZBA: jumle ke lafzon se chehre ka jazba. Shot list mein 'neu' likha ho to bhi daraoni baat par chehra khud badlega."""
import re
L = dict(
 shock=r"achanak|cheekh|bhaag|bhago|bachao|khoon|laash|lash|murda|mar gay|mar chuk|nahi+n? *!|ya allah|yeh kya|kaun hai|peeche mur|gayab|ghayab|zinda|kat[ai] hu",
 fear=r"darr|dar ga|khauf|saaya|saya|bhoot|jinn|chudail|aahat|andhera|andhere|kaanp|thand|dastak|raat ke|akel|kabr|qabr|dulhan|saans|nahi tha|nahi thi|band tha",
 worry=r"pata nahi|samajh nahi|kyun|shayad|ajeeb|kahan|fikar|pareshan|galat|ghalat|nahi mila|mat ja",
 angry=r"chup|jhoot|jhoota|nikal|dafa|himmat|gussa|badla|chhor", cry=r"ro rah|ro par|aansu|maaf|kho di|yaad aat|guzar ga", smi=r"shukriya|khush|hans|mubarak|acha laga|muskur")
def jazba(text, mood='neu'):
    t = text.lower(); n = {k: len(re.findall(p, t)) for k, p in L.items()}
    for k in ('shock', 'cry', 'angry', 'fear', 'worry', 'smi'):
        if n[k]: return k
    return mood
def kab(line, word_times, text):
    """jhatka kis lafz par: pehle shock lafz ka waqt"""
    W = re.findall(r"[\w']+", text.lower()); m = re.search(L['shock'], text.lower())
    if not m: return word_times[0]
    j = len(re.findall(r"[\w']+", text.lower()[:m.start()])); return word_times[min(len(word_times)-1, round(j*(len(word_times)-1)/max(1, len(W)-1)))]
