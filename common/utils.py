from random import randint
from django.core.cache import cache
from django.conf import settings
def geniret_otp():
    return str(randint(100000 , 999999))
     

def cache_otp(email : str):
    otp = geniret_otp()
    cache.set(f'otp_{email}' , otp , timeout=180)
    return otp

def verify_otp(email : str , otp : str):
    seved = cache.get(f"otp_{email}")
    return seved == otp

