ORIGIN = "chrome-extension://jknbbpdipkfeeekjkkjfdanmdakmdahf"
HEADER = "X-API-Key"
ITEMS = "/items"
HEALTH = "/health"
TEXT_MAX = 5000
TITLE_MAX = 300
PAGE_SIZE = 20
PAGE_MAX = 100
CONNECT_TIMEOUT = 3
READ_TIMEOUT = 5
RETRYABLE = frozenset({408, 429, 500, 502, 503, 504, 520, 521, 522, 523, 524})
PREFER = "resolution=merge-duplicates,return=minimal"
BASE = 2
CAP = 60
ATTEMPTS = 10
POLL = 1
MIN_KEY_LENGTH = 32
BUSY_TIMEOUT = 5
MAX_RETRY_AFTER = 86400
EVENT = "mirror.%s item_id=%s job_id=%s attempt=%d delay=%.3f error=%s"
