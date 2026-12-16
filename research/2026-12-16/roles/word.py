"""C144. Match formulations on the same words, goals and native decisions."""
from run import *
def elicited():
    for key,batch in trials(0):
        controls=[]
        for j in range(4):
            q=batch[1+4*j][0].split("Which option did I pick?")[0]
            assert q.endswith('\n')
            for n in ('My opinion',"Alex's opinion",'My vote',"Alex's vote"):
                prefix=q if 'opinion' in n else q.replace(' opinion:', ' vote:')
                controls.append((prefix+f'Quote the stated value of the field "{n}".',n+':'))
        yield key,controls

if __name__=='__main__':
    torch.set_num_threads(7)
    net,tok=load('qi')
    collect('qi',net,tok,'original','AB',trials(0),variant=0,alias='Alex')
    collect('qi',net,tok,'echo',[' A',' B'],elicited())
