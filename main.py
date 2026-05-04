import asyncio
import aiohttp
from datetime import datetime
import json



func_coins = ['bitcoin','ethereum','uniswap','solana','BNB','dogecoin','cardano','chainlink','aster','pepe','aave','ondo','worldcoin','arbitrum','cosmos','render','aptos','raydium','pendle','celestia']

async def parse_crypto(session,coin):
    semaphore = asyncio.Semaphore(5)
    async with semaphore:
        url = "https://api.coingecko.com/api/v3/simple/price"
        params = {
            "ids": coin,
            "vs_currencies": "usd"
        }
        MAX_RETRIES = 3
        delay = 10
        add_delay = 10
        
        for attemps in range(1, MAX_RETRIES+1):
            try:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        price = data[coin]['usd']
                        return {
                            "coin": coin,
                            "price_usd": price,
                            "status": "ok",
                            "http_status": response.status,
                            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        }

                    elif response.status == 429:
                        await asyncio.sleep(delay)
                        delay += add_delay
                        continue
                        
                    return {
                        "coin": coin,
                        "price_usd": None,
                        "status": "not ok",
                        "http_status": response.status,
                        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    }

            except Exception as ex:
                return {
                    "coin": coin,
                    "price_usd": None,
                    "status": "error",
                    "error": str(ex),
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
            
        return {
            "coin": coin,
            "price_usd": None,
            "status": "retries limit",
            "http_status": 429,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
    
def write_to_file(res):
    with open('./parse_crypto/report.json', 'w') as file:
        json.dump(res,file,indent=4)
    

async def main():
    timeout = aiohttp.ClientTimeout(total=30)

    async with aiohttp.ClientSession(timeout=timeout) as session:
        tasks = [parse_crypto(session,coin) for coin in func_coins]
        res = await asyncio.gather(*tasks)
    write_to_file(res)
    print("parse was written")

    

asyncio.run(main())