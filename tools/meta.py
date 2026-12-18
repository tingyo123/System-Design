# Episode metadata: ep -> (english title, slug, type)
EPISODES = {
 1:("Networking Essentials","networking-essentials","concept"),
 2:("API Design","api-design","concept"),
 3:("CAP Theorem","cap-theorem","concept"),
 4:("Consistent Hashing","consistent-hashing","concept"),
 5:("Database Indexing: B-Tree, Geospatial, Inverted Index","database-indexing","concept"),
 6:("Design Bitly (URL Shortener)","design-bitly","design"),
 7:("Design Dropbox / Google Drive","design-dropbox","design"),
 8:("Design Ticketmaster","design-ticketmaster","design"),
 9:("Design Facebook News Feed","design-news-feed","design"),
 10:("Design Tinder","design-tinder","design"),
 11:("Design LeetCode (Online Judge)","design-leetcode","design"),
 12:("Design WhatsApp","design-whatsapp","design"),
 13:("Design Facebook Live Comments","design-live-comments","design"),
 14:("Design Facebook Post Search","design-post-search","design"),
 15:("Design YouTube Top K","design-youtube-top-k","design"),
 16:("Design Uber","design-uber","design"),
 17:("Design YouTube","design-youtube","design"),
 18:("Design a Web Crawler","design-web-crawler","design"),
 19:("Design an Ad Click Aggregator","design-ad-click-aggregator","design"),
 20:("Redis Deep Dive","redis-deep-dive","concept"),
 21:("Elasticsearch Deep Dive","elasticsearch-deep-dive","concept"),
 22:("Kafka Deep Dive","kafka-deep-dive","concept"),
 23:("API Gateway","api-gateway","concept"),
 24:("DynamoDB Deep Dive","dynamodb-deep-dive","concept"),
 25:("Big Data Data Structures: Bloom Filter, Count-Min Sketch, HyperLogLog","probabilistic-data-structures","concept"),
 26:("Proximity Search & Geospatial Indexes","geospatial-indexes","concept"),
 27:("Design Yelp","design-yelp","design"),
 28:("Design an Online Auction (eBay)","design-online-auction","design"),
 29:("Design a Price Tracking Service","design-price-tracker","design"),
 30:("Design Instagram","design-instagram","design"),
 31:("Design a Job Scheduler","design-job-scheduler","design"),
 32:("Design a Payment System","design-payment-system","design"),
 33:("Design Google Docs","design-google-docs","design"),
 34:("Design ChatGPT","design-chatgpt","design"),
 35:("Scaling Writes","scaling-writes","pattern"),
 36:("Dealing with Contention","dealing-with-contention","pattern"),
 37:("Multi-step Processes","multi-step-processes","pattern"),
 38:("Design Metrics Monitoring","design-metrics-monitoring","design"),
 39:("Real-time Updates","realtime-updates","pattern"),
 40:("Scaling Reads","scaling-reads","pattern"),
}
TYPE_LABEL={"concept":"概念與技術","design":"設計題","pattern":"設計模式"}
BV="BV1C6kRzQEdq"
def series(ep): return ("youtube","YouTube 系列") if ep<=26 else ("premium","Premium 系列")
def relpath(ep):
    t,s,_=EPISODES[ep]; return f"{series(ep)[0]}/{ep:02d}-{s}.html"
def video_url(ep,sec=None):
    u=f"https://www.bilibili.com/video/{BV}/?p={ep}"
    return u+(f"&t={sec}" if sec is not None else "")
