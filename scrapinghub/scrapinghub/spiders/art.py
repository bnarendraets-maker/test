import scrapy
from w3lib.url import add_or_replace_parameter
from ..items import ScrapinghubItem


class ArtSpider(scrapy.Spider):
    name = "art"
    allowed_domains = ["pstrial-2019-12-16.toscrape.com"]
    
    def start_requests(self):
        yield scrapy.Request(url='http://pstrial-2019-12-16.toscrape.com/browse/', callback=self.parse_subcats)

    def parse_subcats(self, response):
        sub_cat_urls = [s for s in response.xpath('//div[@id="subcats"]/div/a/@href').getall() if s]
        sub_cat_names = [s.strip() for s in response.xpath('//div[@id="subcats"]/div/a/h3/text()').getall() if s]

        include_sub_cats = ['In Sunsh', 'Summertime']

        for i in range(len(sub_cat_urls)):
            if sub_cat_names[i] in include_sub_cats:
                breadcrumbs = []
                breadcrumbs.append(sub_cat_names[i])
                yield scrapy.Request(url=response.urljoin(sub_cat_urls[i]), callback=self.sub_level_cats, meta={'breadcrumbs': breadcrumbs})

    def sub_level_cats(self, response):
        sub_level_urls = [s for s in response.xpath('//div[@id="subcats"]/div/a/@href').getall() if s]
        sub_level_names = [s.strip() for s in response.xpath('//div[@id="subcats"]/div/a/h3/text()').getall() if s]
        breadcrumbs = response.meta['breadcrumbs']
        if len(sub_level_urls) > 0:
            for i in range(len(sub_level_urls)):
                breadcrumbs = breadcrumbs + [sub_level_names[i]]
                yield scrapy.Request(url=response.urljoin(sub_level_urls[i]), callback=self.sub_level_cats, meta={'breadcrumbs': breadcrumbs})

        else:
            total_items = response.xpath('//label[@class="item-count"]/text()').get(default="").split(' ')
            product_cards = response.xpath('//h1/ancestor::a').getall()
            if len(product_cards) > 0:
                for res in response.xpath('//h1/ancestor::a'):
                    item = ScrapinghubItem()
                    artist_list = []
                    artist = res.xpath('.//h2/text()').get(default="").split('Artist: ')
                    for name in artist:
                        if 'publisher' in name.lower():
                            break
                        artist_list.extend([s.strip() for s in name.split(';') if s.strip()])
                    item['title'] = res.xpath('.//h1/text()').get(default="").strip()
                    item['artist'] = artist_list
                    item['url'] = response.urljoin(res.xpath('.//@href').get())
                    item['category'] = breadcrumbs
                    yield item
                if total_items:
                    for num in range(1, (int(total_items[0])//10)+1):
                        next_page = add_or_replace_parameter(response.url, 'page', num)
                        yield scrapy.Request(url=next_page, callback=self.sub_level_cats, meta={'breadcrumbs': breadcrumbs})

            else:
                return
