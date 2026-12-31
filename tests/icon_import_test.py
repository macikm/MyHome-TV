import os,pathlib,subprocess,tempfile,shutil,json
root=pathlib.Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as d:
    p=pathlib.Path(d);shutil.copyfile(root/'app/import-icons.sh',p/'import-icons.sh')
    mock=p/'luna-send-pub';mock.write_text("""#!/bin/sh
case "$3" in
 */listApps) printf '%s\\n' '{"returnValue":true,"apps":[{"id":"voyo.cz","title":"Oneplay","icon":"icon-aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"}]}' ;;
 */icon) printf '%s\\n' '{"returnValue":true,"data":"data:image/png;base64,AAAA"}' ;;
 *) exit 1 ;;
esac
""")
    mock.chmod(0o755)
    result=subprocess.run(['sh',str(p/'import-icons.sh')],env=dict(os.environ,PATH=str(p)+os.pathsep+os.environ['PATH']),text=True,capture_output=True,check=True)
    data=(p/'local-icons.js').read_text().split(' = ',1)[1].strip().rstrip(';')
    value=json.loads(data)
    assert value['list']['apps'][0]['id']=='voyo.cz'
    assert value['icons']['icon-'+'a'*40]['data']=='data:image/png;base64,AAAA'
    print('Shell import: mock Home Helper data written as valid local JS.')
