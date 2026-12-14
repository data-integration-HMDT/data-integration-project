import asyncio
from crawl4ai import AsyncWebCrawler
import os
from config import settings


settings.USER_AGENT        # Text für den User-Agent
settings.PAUSE_SEKUNDEN    # 2.0
settings.TIMEOUT_SEKUNDEN  # 30
settings.MAX_VERSUCHE      # 3
settings.NICHT_WIEDERHOLEN  # {403, 404}

ziel_ordner = settings.RAW / "mieten"

async def main(url, path, overwrite=None):
    """get markdown from url

    overwrite: None = ask before overwriting an existing file (manual use),
               True = overwrite without asking, False = keep the existing file (pipeline use)
    """
    await _download(url, path, overwrite)


async def _download(url, path, overwrite=None):
    export = await scrape(url)
    result_to_dataRaw(export, path, overwrite)


async def scrape(url):
    """scrape url and return Crawl4AI result object"""
    # attempt to scrape url with retries
    error = None # store error message if all attempts fail

    for attempt in range(settings.MAX_VERSUCHE):
        result = None # stays None if scrape_result() itself fails (e.g. timeout)
        try:
            result = await scrape_result(url) # scrape url and return Crawl4AI result object
            check_result(result) # check if Crawl4AI was successful. Otherwise check_result() will raise Runtime Error
            return result
        except (RuntimeError, TimeoutError) as e: # catching RuntimeError raised by check_result() if Crawl4AI was not successful
            error = e

            if result is not None and result.status_code in settings.NICHT_WIEDERHOLEN: # if status code is in NICHT_WIEDERHOLEN, do not retry
                raise RuntimeError(f"Alle Versuche zum Abrufen von {url} fehlgeschlagen: \n{error}")

            if attempt < settings.MAX_VERSUCHE - 1: # pause between attempts if not last attempt
                await asyncio.sleep(settings.PAUSE_SEKUNDEN * (attempt + 1))

    # print error message if all attempts fail
    raise RuntimeError(f"Alle Versuche zum Abrufen von {url} fehlgeschlagen: \n{error}")


async def scrape_result(url):
    async with AsyncWebCrawler() as crawler:
        result = await crawler.arun(url=url)
        return result


def result_to_dataRaw(result, p, overwrite=None):
    """write result to file in data/raw

    overwrite: None = ask the user, True = overwrite without asking, False = keep the existing file
    """

    # check if Crawl4AI was successful
    check_result(result)
    # point path to data/raw
    path = settings.RAW / p

    # check if file exists
    if os.path.isfile(path):
        if overwrite is None:
            # ask user if they want to overwrite
            overwrite = input(f"Datei {p} existiert bereits. Überschreiben?").lower().startswith("y")
        if not overwrite:
            print("Export abgebrochen.")
            return
        else:
            print(f"Überschreibe Datei {path}.")

    # create folder if it does not exist yet (data/raw/ is not in Git)
    os.makedirs(os.path.dirname(path), exist_ok=True)

    # write result to file
    with open(path, "w", encoding="utf-8") as file:
        file.write(result.markdown)


def check_result(result):
    """check if Crawl4AI was successful. Otherwise raise an Runtime Error and output Error message """
    if not result.success:
        raise RuntimeError(
            f"Abruf fehlgeschlagen: {result.url} "
            f"(Status {result.status_code}): {result.error_message}"
        )


if __name__ == "__main__":
    export = asyncio.run(main("https://mietspiegeltabelle.de/mietspiegel-koeln/", "mieten/mietspiegel-koeln.md"))
    
