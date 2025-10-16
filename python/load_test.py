import asyncio
import aiohttp
import time
import statistics

URL = 'http://127.0.0.1:8000/api/products'
CONCURRENCY = 100

async def fetch(session):
    start = time.perf_counter()
    try:
        async with session.get(URL) as resp:
            await resp.text()
            return time.perf_counter() - start, resp.status
    except Exception:
        return time.perf_counter() - start, 0

async def run():
    async with aiohttp.ClientSession() as session:
        tasks = [fetch(session) for _ in range(CONCURRENCY)]
        results = await asyncio.gather(*tasks)

    times = [r[0]*1000 for r in results if r[1] and r[1] < 500]
    statuses = [r[1] for r in results]
    total = len(results)
    success = sum(1 for s in statuses if s and s < 500)
    failed = total - success

    if times:
        print('Total requests:', total)
        print('Successful:', success)
        print('Failed:', failed)
        print('Min response: {:.0f}ms'.format(min(times)))
        print('Max response: {:.0f}ms'.format(max(times)))
        print('Average: {:.0f}ms'.format(statistics.mean(times)))
        print('95th percentile: {:.0f}ms'.format(sorted(times)[int(len(times)*0.95)-1]))
    else:
        print('No successful requests')

if __name__ == '__main__':
    asyncio.run(run())
