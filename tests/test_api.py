from fastapi.testclient import TestClient
from backend.main import app
client=TestClient(app)
def test_health():assert client.get('/api/health').json()=={'status':'ok'}
def test_create_update():
    body={'title':'UPI payment crashes','description':'Application crashes during payment on Android 14','steps':'Open checkout; tap Pay','expected':'Payment screen opens','actual':'Application crashes','environment':'Android 14'}
    response=client.post('/api/bugs',json=body);assert response.status_code==201
    bug=response.json();assert bug['status']=='Open'
    changed=client.patch('/api/bugs/'+bug['id']+'/status',json={'status':'In Progress'});assert changed.status_code==200
    assert changed.json()['status']=='In Progress'
    assert len(changed.json()['history'])==2
    assert client.get('/api/bugs/'+bug['id']).json()['status']=='In Progress'
def test_validation():assert client.post('/api/bugs',json={'title':'bad'}).status_code==422
