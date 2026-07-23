
def parse_deck_text(s):
    strings = s.split('\n')
    result = []

    for string in strings:
        if not string.strip():
            continue
        elif ' - '  not in string:
            continue
        elif string:
            s2 = string.split(' - ')
            front = s2[1].strip()
            answers = s2[0].split(',')
            answers = [ans.strip() for ans in answers]
            result.append({"front": front, "answers": answers})
        

    return result
