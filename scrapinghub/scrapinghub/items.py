# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

from scrapy.item import Item, Field


class ScrapinghubItem(Item):
    # define the fields for your item here like:
    title = Field(serializer = str)
    url = Field(serializer = str)
    artist = Field(serializer = list)
    category = Field(serializer= list)
    pass
