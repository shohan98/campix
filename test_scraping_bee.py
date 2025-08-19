#  Install the Python Requests library:
# `pip install requests`
import json
import requests
from datetime import datetime
def send_request():
    response = requests.get(
        url='https://app.scrapingbee.com/api/v1',
        params={
            'api_key': 'PVDN4FXYCCPZ4VKF5MWB895IO8X4440P68R548E968179KMLPEGVOYHGDRJ05I1UHUWSSUZ5QFHI9BVC',
            'url': 'https://play.google.com/store/apps/details?id=com.server.auditor.ssh.client&hl=en',
            'custom_google': 'true',
            'json_response': 'true',
            'screenshot': 'true'
        },
    )
    print('Response HTTP Status Code: ', response.status_code)
    # print('Response HTTP Response Body: ', response.content)
    with open('response.json', 'w') as f:
        f.write(json.dumps(response.json(), indent=4))
print('.'*15, datetime.now(), '.'*15)
send_request()
print('.'*15, datetime.now(), '.'*15)