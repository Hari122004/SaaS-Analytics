import os
import inspect
from supabase import create_client
from dotenv import load_dotenv

load_dotenv()

print('Supabase SDK version:')
import supabase
print(getattr(supabase, '__version__', 'unknown'))

url = os.getenv('SUPABASE_URL')
key = os.getenv('SUPABASE_KEY')
print('SUPABASE_URL:', url)
print('SUPABASE_KEY:', 'SET' if key else 'MISSING')

client = create_client(url, key)
auth = client.auth
print('Auth methods containing oauth:')
print([m for m in dir(auth) if 'oauth' in m.lower()])

if hasattr(auth, 'sign_in_with_oauth'):
    print('sign_in_with_oauth signature:')
    print(inspect.signature(auth.sign_in_with_oauth))
    print('source:')
    try:
        print(inspect.getsource(auth.sign_in_with_oauth))
    except Exception as exc:
        print('source unavailable:', exc)

    print('\nAuth dir contains:')
    print([m for m in dir(auth) if m.startswith('_get') or 'oauth' in m.lower()])
    if hasattr(auth, '_get_url_for_provider'):
        try:
            print('\n_get_url_for_provider source:')
            print(inspect.getsource(auth._get_url_for_provider))
        except Exception as exc:
            print('source unavailable:', exc)
        try:
            url = auth._get_url_for_provider(f'{auth._url}/authorize', 'google', {'redirect_to': os.getenv('SUPABASE_REDIRECT_URL')})
            print('generated url:', url)
        except Exception as exc:
            print('error generating url:', exc)
    else:
        print('_get_url_for_provider not found')
