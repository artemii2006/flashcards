import unicodedata
import re


def normalize(s: str, strip_diacritics: bool = False) -> str:
    normalized = ' '.join(re.sub(r'[.!,?:;]', '', s.strip().lower()).split())
    if strip_diacritics:
        decomposed = unicodedata.normalize("NFKD", normalized)
        return "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return normalized



def check_answer(user_input: str, accepted: list[str], *, strip_diacritics: bool = False):
    user_input = normalize(user_input, strip_diacritics=strip_diacritics)
    if not user_input:
        return False
    accepted = [normalize(word, strip_diacritics=strip_diacritics) for word in accepted]

    return user_input in accepted
    


    
