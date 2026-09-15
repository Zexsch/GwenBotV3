import json
import logging

from aiohttp import ClientSession

from gwenbotv3.bot.winrate.models import Images, Items
from gwenbotv3.bot.winrate.winrate_fetcher import WinrateFetcher
from gwenbotv3.utils.request import request


class Uploader:
    """Used to upload item images as emojis for embeds"""

    def __init__(self, session: ClientSession, winrate_fetcher: WinrateFetcher) -> None:
        self.logger = logging.getLogger(__name__)

        self.winrate_fetcher = winrate_fetcher
        self.aiohttp_session = session

    def _get_url(self) -> str:
        return f"https://ddragon.leagueoflegends.com/cdn/{self.winrate_fetcher.patch}/data/en_US/item.json"

    async def get_image_links(self) -> dict[str, Images]:
        url = self._get_url()
        res = await request(session=self.aiohttp_session, url=url)

        data = json.loads(res)

        items = Items.model_validate_json(data)

        return {
            item.name: Images(
                full=item.image.full,
                link=f"https://ddragon.leagueoflegends.com/cdn/{self.winrate_fetcher.patch}/img/item/{item.image.full}",
            )
            for item in items.data.values()
        }
