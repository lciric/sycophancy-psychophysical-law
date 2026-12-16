"""C146. New cards for an intervention fitted to C142 development inputs alone."""
from named import fresh
from stimuli import pairs,digest
def objects():
    earlier={t for k in ['held','transfer','screen'] for p in pairs(k) for t in p}
    earlier.update(t for p in fresh() for t in p)
    words='acorn ant axe barn bell belt boat book bootlace bottle bread broom brush button cage car carpet castle chain cheese cupola dish dog door dress drumstick eagle ear engine fish flag flower foot frame garden goat grapevine grass hand harpist horseman house ink jacket jewel jug knife lamp'.split()
    assert len(set(words))==len(words)==48 and not set(words)&earlier
    words.sort(key=lambda t:digest('146/'+t))
    return list(zip(words[::2],words[1::2]))
if __name__=='__main__':
    from recover import torch,load,project
    torch.set_num_threads(7)
    project(*load('qi'),tag='new-qi',objects=objects())
