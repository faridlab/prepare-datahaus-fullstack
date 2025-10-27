# ⚡ Redis/ElastiCache Complete Tutorial

*From "What's a Cache?" to "Building High-Performance Applications"*

---

## 📚 Table of Contents

1. [What is Redis/ElastiCache?](#what-is-rediselastiache)
2. [Simple Explanation](#simple-explanation)
3. [Technical Deep Dive](#technical-deep-dive)
4. [Setting Up ElastiCache](#setting-up-elasticache)
5. [Redis Data Types and Operations](#redis-data-types-and-operations)
6. [Caching Strategies](#caching-strategies)
7. [Session Management](#session-management)
8. [Rate Limiting](#rate-limiting)
9. [Real-World Examples](#real-world-examples)

---

## 🎯 What is Redis/ElastiCache?

### Simple Answer:
Redis is like a **super-fast mini-fridge** next to your kitchen counter where you keep frequently used ingredients. Instead of walking to the big pantry (database) every time, you grab what you need from this instant-access fridge. ElastiCache is Amazon's managed version of Redis.

### Technical Answer:
Redis is an in-memory data structure store used as a database, cache, message broker, and queue. Amazon ElastiCache for Redis is a fully managed Redis service that provides enhanced security, automatic patching, failure recovery, and monitoring.

---

## 🧒 Simple Explanation

### The Smart Chef Analogy

Imagine you're a chef in a busy restaurant:

#### Without Redis (No Mini-Fridge):
- Every time someone orders salt, you walk to the basement pantry
- You search through shelves to find the salt
- You walk back up to the kitchen
- This takes 30 seconds for each request
- Your customers wait impatiently

#### With Redis (Mini-Fridge):
- Keep salt, pepper, and other frequently used spices in a mini-fridge next to your station
- When someone orders salt, you grab it instantly
- If you need something from the basement, you still go there
- But 80% of requests are satisfied instantly from the mini-fridge
- Customers get their food much faster!

### Real-World Example: Instagram Feed

When you open Instagram:

1. **Without Redis**: Every time you refresh, Instagram queries the database for all your friends' posts, sorts them, applies filters, then shows your feed
2. **With Redis**: Instagram caches your feed in Redis
   - First request: Get from database, store in Redis for 5 minutes
   - Next refresh: Get from Redis instantly
   - After 5 minutes: Fresh data from database, update cache
   - Result: 100x faster page loads!

---

## 🔬 Technical Deep Dive

### Redis Architecture

```
Application → Redis Client → Redis Server (ElastiCache)
     ↓              ↓               ↓
   Python/Node      Network        In-Memory
     App           Connection      Data Store
                    Pool           (RAM-based)
```

### Key Concepts

#### 1. **In-Memory Storage**
- Data stored in RAM (not disk)
- Extremely fast read/write operations
- Data is volatile (lost on restart unless persisted)

#### 2. **Data Types**
```python
# Strings (Simple key-value)
SET user:1000 "John Doe"
GET user:1000

# Lists (Ordered collections)
RPUSH mylist "item1"
RPUSH mylist "item2"
LRANGE mylist 0 -1

# Hashes (Objects with multiple fields)
HSET user:1000 name "John Doe"
HSET user:1000 email "john@example.com"
HGETALL user:1000

# Sets (Unique collections)
SADD mytags "python"
SADD mytags "redis"
SMEMBERS mytags

# Sorted Sets (Sets with scores)
ZADD leaderboard 100 "player1"
ZADD leaderboard 95 "player2"
ZREVRANGE leaderboard 0 10
```

#### 3. **Persistence Options**
```yaml
# RDB (Snapshot)
save 900 1     # Save if at least 1 key changed in 900 seconds
save 300 10    # Save if at least 10 keys changed in 300 seconds
save 60 10000  # Save if at least 10000 keys changed in 60 seconds

# AOF (Append Only File)
appendonly yes
appendfsync everysec  # Sync every second
```

#### 4. **Memory Management**
```yaml
# Memory eviction policies
maxmemory 2gb                # Maximum memory limit
maxmemory-policy allkeys-lru  # Evict least recently used keys
```

### Redis Performance Characteristics

| Operation | Time Complexity | Typical Speed |
|-----------|------------------|---------------|
| GET/SET | O(1) | 100,000+ ops/sec |
| HGET/HSET | O(1) | 100,000+ ops/sec |
| LPUSH/LPOP | O(1) | 100,000+ ops/sec |
| ZADD/ZRANGE | O(log N) | 50,000+ ops/sec |
| SCAN | O(1) per item | Depends on dataset |

---

## 🛠️ Setting Up ElastiCache

### Step 1: Create Redis Cluster

#### Using AWS Console
1. Go to AWS Management Console
2. Search for "ElastiCache" and click it
3. Click **"Create cluster"**
4. Choose **"Redis"** as engine
5. **Cluster name**: "my-redis-cluster"
6. **Description**: "Redis cluster for my application"

#### Step 2: Configure Cluster Settings

##### Basic Configuration
```yaml
# Cluster settings
Engine: Redis
Engine version: 7.0 (latest stable)
Port: 6379 (default Redis port)
Parameter group: default.redis7
Maintenance window: Sundays 3:00-5:00 AM UTC
```

##### Node Configuration
```yaml
# Node type (choose based on needs)
Cache node type:
  - cache.t3.micro (Free tier eligible)
  - cache.t3.small
  - cache.t3.medium
  - cache.r6g.large (production)

# For development: cache.t3.micro (512MB, free tier)
# For production: cache.r6g.large (13GB, high performance)
```

##### Number of Replicas
```yaml
# Multi-AZ with Auto-Failover
Number of replicas: 1 (recommended for production)
# Primary + 1 replica = 2 nodes total
```

#### Step 3: Network Configuration

##### VPC Selection
```yaml
# Choose your application's VPC
VPC: your-app-vpc
Subnet group: Create new or use existing
- Subnet 1: us-east-1a
- Subnet 2: us-east-1b  # Different availability zone
```

##### Security
```yaml
# Security group configuration
Security group: redis-sg
Inbound rules:
  - Port: 6379
  - Source: sg-xxxxx (Your app's security group)
  - Protocol: TCP
```

#### Step 4: Advanced Settings

##### Encryption
```yaml
Encryption at rest: Enabled
Encryption in transit: Enabled
Auth token: Generate strong password
```

##### Backup
```yaml
Backup:
  Backup window: Daily at 2:00 AM UTC
  Backup retention period: 30 days
  Snapshotting: Enabled
```

### Step 5: Review and Create

1. Review all settings
2. Click **"Create cluster"**
3. Wait for cluster to be created (5-10 minutes)
4. Copy the **Primary Endpoint** for connection

---

## 🔌 Connecting to ElastiCache

### Python Connection Setup

#### Step 1: Install Redis Client
```bash
pip install redis django-redis
```

#### Step 2: Configure Django Settings

```python
# config/settings/production.py
import os

# Redis configuration for ElastiCache
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': os.environ.get('REDIS_URL', 'redis://your-redis-cluster.xxxxx.cache.amazonaws.com:6379/0'),
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
            'CONNECTION_POOL_KWARGS': {
                'max_connections': 50,
                'retry_on_timeout': True,
                'socket_connect_timeout': 5,
                'socket_timeout': 5,
                'health_check_interval': 30,
            }
        },
        'KEY_PREFIX': 'myapp',
        'TIMEOUT': 300,  # 5 minutes default
    },
    'sessions': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': os.environ.get('REDIS_URL', 'redis://your-redis-cluster.xxxxx.cache.amazonaws.com:6379/1'),
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        },
        'KEY_PREFIX': 'sessions',
        'TIMEOUT': 3600,  # 1 hour
    }
}

# Session configuration
SESSION_ENGINE = 'django.contrib.sessions.backends.cache'
SESSION_CACHE_ALIAS = 'sessions'

# Rate limiting cache
RATE_LIMIT_CACHE = {
    'BACKEND': 'django_redis.cache.RedisCache',
    'LOCATION': os.environ.get('REDIS_URL', 'redis://your-redis-cluster.xxxxx.cache.amazonaws.com:6379/2'),
    'OPTIONS': {
        'CLIENT_CLASS': 'django_redis.client.DefaultClient',
    },
    'KEY_PREFIX': 'ratelimit',
    'TIMEOUT': 3600,
}
```

#### Step 3: Connection Test Script

```python
# test_redis_connection.py
import redis
import os
import time
from django.core.cache import cache

def test_redis_connection():
    """Test Redis connection and basic operations"""
    try:
        # Test direct Redis connection
        redis_client = redis.Redis(
            host=os.environ.get('REDIS_HOST', 'your-redis-cluster.xxxxx.cache.amazonaws.com'),
            port=6379,
            password=os.environ.get('REDIS_PASSWORD'),
            decode_responses=True
        )

        # Test basic operations
        redis_client.set('test_key', 'Hello Redis!')
        value = redis_client.get('test_key')

        if value == 'Hello Redis!':
            print("✅ Direct Redis connection successful!")
        else:
            print("❌ Direct Redis connection failed")
            return False

        # Test Django cache
        cache.set('django_test', 'Hello Django!', timeout=60)
        django_value = cache.get('django_test')

        if django_value == 'Hello Django!':
            print("✅ Django Redis cache working!")
        else:
            print("❌ Django Redis cache failed")
            return False

        # Test performance
        start_time = time.time()
        for i in range(1000):
            cache.set(f'perf_test_{i}', f'value_{i}', timeout=60)
        for i in range(1000):
            cache.get(f'perf_test_{i}')
        end_time = time.time()

        ops_per_second = 2000 / (end_time - start_time)
        print(f"✅ Performance test: {ops_per_sec:.0f} operations/second")

        return True

    except Exception as e:
        print(f"❌ Redis connection failed: {e}")
        return False

if __name__ == "__main__":
    test_redis_connection()
```

### Connection with Authentication

```python
# redis_with_auth.py
import redis

def create_authenticated_connection():
    """Create Redis connection with authentication"""

    # Connection details
    redis_host = 'your-redis-cluster.xxxxx.cache.amazonaws.com'
    redis_port = 6379
    redis_password = os.environ.get('REDIS_PASSWORD')  # From ElastiCache console

    # Create Redis client
    redis_client = redis.Redis(
        host=redis_host,
        port=redis_port,
        password=redis_password,
        decode_responses=True,  # Return strings instead of bytes
        socket_connect_timeout=5,
        socket_timeout=5,
        retry_on_timeout=True,
        health_check_interval=30
    )

    # Test connection
    try:
        redis_client.ping()
        print("✅ Redis connection successful!")
        return redis_client
    except Exception as e:
        print(f"❌ Redis connection failed: {e}")
        return None

# Usage
redis_client = create_authenticated_connection()
if redis_client:
    redis_client.set('key', 'value')
    print(redis_client.get('key'))
```

---

## 📝 Redis Data Types and Operations

### 1. Strings (Key-Value Pairs)

```python
import redis
from django.core.cache import cache

# Direct Redis operations
redis_client = redis.Redis(host='localhost', port=6379, decode_responses=True)

# Basic string operations
redis_client.set('user:1000:name', 'John Doe')
redis_client.set('user:1000:email', 'john@example.com')
redis_client.set('counter', 1)

# Get values
name = redis_client.get('user:1000:name')  # 'John Doe'
email = redis_client.get('user:1000:email')  # 'john@example.com'
counter = redis_client.get('counter')  # '1'

# Atomic operations
redis_client.incr('counter')  # 2
redis_client.incrby('counter', 10)  # 12
redis_client.decr('counter')  # 11

# With expiration
redis_client.setex('temporary_data', 60, 'expires in 60 seconds')

# Using Django cache (recommended)
cache.set('user:1000:profile', {'name': 'John', 'age': 30}, timeout=300)
profile = cache.get('user:1000:profile')
```

### 2. Hashes (Objects)

```python
# User profile as hash
redis_client.hset('user:1000', mapping={
    'name': 'John Doe',
    'email': 'john@example.com',
    'age': 30,
    'city': 'New York'
})

# Get specific fields
name = redis_client.hget('user:1000', 'name')  # 'John Doe'
email = redis_client.hget('user:1000', 'email')  # 'john@example.com'

# Get all fields
user_data = redis_client.hgetall('user:1000')
# {'name': 'John Doe', 'email': 'john@example.com', 'age': '30', 'city': 'New York'}

# Update specific field
redis_client.hset('user:1000', 'age', 31)

# Check if field exists
exists = redis_client.hexists('user:1000', 'phone')  # False

# Delete field
redis_client.hdel('user:1000', 'city')
```

### 3. Lists (Ordered Collections)

```python
# Activity feed
redis_client.delete('activity:user:1000')

# Add activities (newest first)
redis_client.lpush('activity:user:1000', 'posted_photo')
redis_client.lpush('activity:user:1000', 'liked_post')
redis_client.lpush('activity:user:1000', 'commented_post')

# Get recent activities
recent_activities = redis_client.lrange('activity:user:1000', 0, 9)
# ['commented_post', 'liked_post', 'posted_photo']

# Get length
activity_count = redis_client.llen('activity:user:1000')  # 3

# Remove from end (oldest)
old_activity = redis_client.rpop('activity:user:1000')
```

### 4. Sets (Unique Collections)

```python
# User tags
redis_client.delete('tags:user:1000')

# Add tags
redis_client.sadd('tags:user:1000', 'python', 'django', 'redis', 'aws')
redis_client.sadd('tags:user:1000', 'python')  # No duplicate

# Get all tags
user_tags = redis_client.smembers('tags:user:1000')
# {'python', 'django', 'redis', 'aws'}

# Check membership
has_python = redis_client.sismember('tags:user:1000', 'python')  # True
has_java = redis_client.sismember('tags:user:1000', 'java')  # False

# Set operations
redis_client.sadd('tags:user:1001', 'python', 'javascript', 'react')

# Union (all tags from both users)
all_tags = redis_client.sunion('tags:user:1000', 'tags:user:1001')

# Intersection (common tags)
common_tags = redis_client.sinter('tags:user:1000', 'tags:user:1001')
```

### 5. Sorted Sets (Scored Collections)

```python
# Leaderboard
redis_client.delete('leaderboard:game')

# Add players with scores
redis_client.zadd('leaderboard:game', {
    'player1': 1000,
    'player2': 850,
    'player3': 1200,
    'player4': 650
})

# Get top 10 players (highest scores first)
top_players = redis_client.zrevrange('leaderboard:game', 0, 9, withscores=True)
# [('player3', 1200), ('player1', 1000), ('player2', 850), ('player4', 650)]

# Get player rank
player_rank = redis_client.zrevrank('leaderboard:game', 'player1')  # 1 (0-indexed)

# Update score
redis_client.zincrby('leaderboard:game', 50, 'player1')  # player1 now has 1050

# Get players with specific score range
high_scorers = redis_client.zrangebyscore('leaderboard:game', 800, 1000)
```

---

## 🎯 Caching Strategies

### 1. Cache-Aside (Lazy Loading)

```python
from django.core.cache import cache
from apps.core.models import User

def get_user_profile(user_id):
    """Get user profile with cache-aside pattern"""
    cache_key = f'user_profile:{user_id}'

    # Try to get from cache first
    profile = cache.get(cache_key)
    if profile:
        print("✅ Profile from cache")
        return profile

    # Cache miss - get from database
    print("📥 Profile from database")
    try:
        user = User.objects(user_id=user_id).first()
        if user:
            profile = user.to_dict()
            # Store in cache for 5 minutes
            cache.set(cache_key, profile, timeout=300)
            return profile
    except Exception as e:
        print(f"❌ Database error: {e}")

    return None

def update_user_profile(user_id, profile_data):
    """Update user profile and invalidate cache"""
    try:
        # Update database
        user = User.objects(user_id=user_id).first()
        if user:
            user.update_profile(profile_data)

            # Invalidate cache
            cache_key = f'user_profile:{user_id}'
            cache.delete(cache_key)

            print("✅ Profile updated and cache invalidated")
            return True
    except Exception as e:
        print(f"❌ Update failed: {e}")

    return False
```

### 2. Write-Through Caching

```python
def create_user(user_data):
    """Create user with write-through caching"""
    try:
        # Create in database
        user = User.create_user(**user_data)
        profile = user.to_dict()

        # Immediately cache the result
        cache_key = f'user_profile:{user.user_id}'
        cache.set(cache_key, profile, timeout=300)

        print("✅ User created and cached")
        return profile

    except Exception as e:
        print(f"❌ User creation failed: {e}")
        return None
```

### 3. Write-Behind Caching

```python
from django.db import transaction
import threading
import time

write_behind_queue = []

def schedule_cache_update(cache_key, data):
    """Schedule cache update for write-behind pattern"""
    write_behind_queue.append((cache_key, data, time.time()))

def process_write_behind_queue():
    """Process write-beind queue in background"""
    while write_behind_queue:
        cache_key, data, timestamp = write_behind_queue[0]

        # Update cache
        cache.set(cache_key, data, timeout=300)
        write_behind_queue.pop(0)

        print(f"✅ Cache updated: {cache_key}")

# Run this in a background thread or scheduled task
threading.Thread(target=process_write_behind_queue, daemon=True).start()

def update_user_async(user_id, profile_data):
    """Update user asynchronously (write-behind)"""
    try:
        # Update database immediately
        user = User.objects(user_id=user_id).first()
        if user:
            user.update_profile(profile_data)

            # Schedule cache update
            cache_key = f'user_profile:{user_id}'
            schedule_cache_update(cache_key, user.to_dict())

            return True
    except Exception as e:
        print(f"❌ Async update failed: {e}")

    return False
```

### 4. Multi-Level Caching

```python
import time
from functools import wraps

def multi_level_cache(local_cache_size=100):
    """Multi-level caching decorator"""

    # Local memory cache (L1)
    local_cache = {}
    cache_times = {}

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Create cache key
            cache_key = f"{func.__name__}:{hash(str(args) + str(kwargs))}"
            current_time = time.time()

            # L1: Local memory cache
            if cache_key in local_cache:
                age = current_time - cache_times[cache_key]
                if age < 60:  # 1 minute
                    print("✅ L1 Cache hit (local memory)")
                    return local_cache[cache_key]

            # L2: Redis cache
            result = cache.get(cache_key)
            if result is not None:
                print("✅ L2 Cache hit (Redis)")
                # Update local cache
                if len(local_cache) >= local_cache_size:
                    # Remove oldest item
                    oldest_key = min(cache_times.keys(), key=cache_times.get)
                    del local_cache[oldest_key]
                    del cache_times[oldest_key]

                local_cache[cache_key] = result
                cache_times[cache_key] = current_time
                return result

            # L3: Database
            print("📥 Cache miss - fetching from database")
            result = func(*args, **kwargs)

            # Cache at all levels
            cache.set(cache_key, result, timeout=300)  # L2: Redis (5 minutes)
            local_cache[cache_key] = result  # L1: Local
            cache_times[cache_key] = current_time

            return result

        return wrapper
    return decorator

# Usage
@multi_level_cache(local_cache_size=50)
def get_user_activity(user_id, limit=10):
    """Get user activity with multi-level caching"""
    # This function will be cached at multiple levels
    return UserActivityService.get_user_activity(user_id, limit)
```

---

## 🔄 Session Management

### Django Session Configuration

```python
# config/settings/production.py
SESSION_ENGINE = 'django.contrib.sessions.backends.cache'
SESSION_CACHE_ALIAS = 'sessions'
SESSION_COOKIE_SECURE = True
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_AGE = 3600  # 1 hour
SESSION_COOKIE_SAMESITE = 'Lax'
```

### Custom Session Backend

```python
# apps/shared/session_backend.py
import redis
import json
import time
from django.contrib.sessions.backends.base import SessionBase

class RedisSessionBackend:
    """Custom Redis session backend with enhanced features"""

    def __init__(self, redis_url):
        self.redis_client = redis.from_url(redis_url, decode_responses=True)

    def create_session(self, session_key, session_data):
        """Create new session"""
        session_info = {
            'data': session_data,
            'created_at': time.time(),
            'last_accessed': time.time(),
            'access_count': 0
        }

        # Store session with 1-hour expiration
        self.redis_client.setex(
            f'session:{session_key}',
            3600,  # 1 hour
            json.dumps(session_info)
        )

        return session_key

    def get_session(self, session_key):
        """Get session data"""
        session_data = self.redis_client.get(f'session:{session_key}')

        if not session_data:
            return None

        session_info = json.loads(session_data)

        # Update access info
        session_info['last_accessed'] = time.time()
        session_info['access_count'] += 1

        # Update session with new access info
        self.redis_client.setex(
            f'session:{session_key}',
            3600,
            json.dumps(session_info)
        )

        return session_info['data']

    def update_session(self, session_key, session_data):
        """Update session data"""
        session_info = {
            'data': session_data,
            'last_accessed': time.time(),
            'access_count': 0
        }

        self.redis_client.setex(
            f'session:{session_key}',
            3600,
            json.dumps(session_info)
        )

    def delete_session(self, session_key):
        """Delete session"""
        self.redis_client.delete(f'session:{session_key}')

    def get_session_info(self, session_key):
        """Get session metadata"""
        session_data = self.redis_client.get(f'session:{session_key}')

        if not session_data:
            return None

        session_info = json.loads(session_data)
        return {
            'created_at': session_info['created_at'],
            'last_accessed': session_info['last_accessed'],
            'access_count': session_info['access_count'],
            'session_age': time.time() - session_info['created_at']
        }

# Usage in views
from apps.shared.session_backend import RedisSessionBackend

def login_view(request):
    """Login with enhanced session management"""
    session_backend = RedisSessionBackend(os.environ.get('REDIS_URL'))

    # Authenticate user
    user = authenticate_user(request.data)
    if user:
        # Create session
        session_key = f"user_session_{user.user_id}"
        session_data = {
            'user_id': str(user.user_id),
            'email': user.email,
            'name': user.profile.full_name,
            'role': user.role
        }

        session_key = session_backend.create_session(session_key, session_data)

        # Set cookie
        response = JsonResponse({'message': 'Login successful'})
        response.set_cookie('session_id', session_key, max_age=3600, httponly=True, secure=True)
        return response
```

### Session Analytics

```python
def get_active_sessions():
    """Get statistics about active sessions"""
    redis_client = redis.from_url(os.environ.get('REDIS_URL'))

    # Get all session keys
    session_keys = redis_client.keys('session:*')

    total_sessions = len(session_keys)
    current_time = time.time()

    age_stats = {
        '0-5min': 0,
        '5-30min': 0,
        '30min-1hr': 0,
        '1hr+': 0
    }

    access_count_stats = {}

    for key in session_keys:
        try:
            session_data = json.loads(redis_client.get(key))

            # Age statistics
            age = current_time - session_data['created_at']
            if age < 300:  # 5 minutes
                age_stats['0-5min'] += 1
            elif age < 1800:  # 30 minutes
                age_stats['5-30min'] += 1
            elif age < 3600:  # 1 hour
                age_stats['30min-1hr'] += 1
            else:
                age_stats['1hr+'] += 1

            # Access count statistics
            count = session_data['access_count']
            access_count_stats[count] = access_count_stats.get(count, 0) + 1

        except Exception as e:
            print(f"Error processing session {key}: {e}")

    return {
        'total_sessions': total_sessions,
        'age_distribution': age_stats,
        'access_count_distribution': dict(sorted(access_count_stats.items())),
        'timestamp': current_time
    }
```

---

## ⚡ Rate Limiting

### Token Bucket Algorithm

```python
import time
from django.core.cache import cache

class RateLimiter:
    """Token bucket rate limiter"""

    def __init__(self, redis_client):
        self.redis = redis_client

    def is_allowed(self, key, capacity, refill_rate):
        """
        Check if request is allowed

        Args:
            key: Unique identifier (IP, user_id, etc.)
            capacity: Maximum number of tokens
            refill_rate: Tokens added per second
        """
        current_time = time.time()

        # Get current bucket state
        bucket_key = f"rate_limit:{key}"
        bucket_data = self.redis.hgetall(bucket_key)

        if not bucket_data:
            # New bucket
            tokens = capacity
            last_refill = current_time
        else:
            tokens = float(bucket_data['tokens'])
            last_refill = float(bucket_data['last_refill'])

            # Add tokens based on elapsed time
            elapsed = current_time - last_refill
            tokens = min(capacity, tokens + elapsed * refill_rate)

        # Check if request is allowed
        if tokens >= 1:
            tokens -= 1

            # Update bucket state
            self.redis.hset(bucket_key, {
                'tokens': tokens,
                'last_refill': current_time
            })

            # Set expiration
            self.redis.expire(bucket_key, 3600)

            return True
        else:
            # Update bucket state without consuming token
            self.redis.hset(bucket_key, {
                'tokens': tokens,
                'last_refill': current_time
            })

            self.redis.expire(bucket_key, 3600)

            return False

# Django middleware implementation
class RateLimitMiddleware:
    """Django middleware for rate limiting"""

    def __init__(self, get_response):
        self.get_response = get_response
        self.limiter = RateLimiter(redis.from_url(os.environ.get('REDIS_URL')))

    def __call__(self, request):
        # Get client identifier
        client_id = self.get_client_id(request)

        # Different limits for different endpoints
        if request.path.startswith('/api/auth/'):
            # Auth endpoints: 5 requests per minute
            allowed = self.limiter.is_allowed(client_id, 5, 1/60)
            limit = "5 requests per minute"
        elif request.path.startswith('/api/upload/'):
            # Upload endpoints: 2 requests per minute
            allowed = self.limiter.is_allowed(client_id, 2, 1/60)
            limit = "2 requests per minute"
        else:
            # General API: 100 requests per minute
            allowed = self.limiter.is_allowed(client_id, 100, 100/60)
            limit = "100 requests per minute"

        if not allowed:
            return JsonResponse({
                'error': 'Rate limit exceeded',
                'limit': limit,
                'retry_after': 60
            }, status=429)

        response = self.get_response(request)

        # Add rate limit headers
        response['X-RateLimit-Limit'] = limit
        response['X-RateLimit-Remaining'] = self.get_remaining_tokens(client_id)

        return response

    def get_client_id(self, request):
        """Get unique client identifier"""
        # Try to get user ID from authentication
        if hasattr(request, 'user') and request.user.is_authenticated:
            return f"user:{request.user.user_id}"

        # Fall back to IP address
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR')

        return f"ip:{ip}"

    def get_remaining_tokens(self, client_id):
        """Get remaining tokens for client"""
        bucket_key = f"rate_limit:{client_id}"
        bucket_data = self.limiter.redis.hgetall(bucket_key)

        if bucket_data:
            return int(float(bucket_data['tokens']))
        return 0
```

### Fixed Window Counter

```python
class FixedWindowRateLimiter:
    """Fixed window counter rate limiter"""

    def __init__(self, redis_client):
        self.redis = redis_client

    def is_allowed(self, key, max_requests, window_seconds):
        """
        Check if request is allowed using fixed window

        Args:
            key: Unique identifier
            max_requests: Maximum requests per window
            window_seconds: Window size in seconds
        """
        current_time = int(time.time())
        window_start = current_time - (current_time % window_seconds)
        window_key = f"fixed_limit:{key}:{window_start}"

        # Get current count
        current_count = self.redis.get(window_key)
        if current_count is None:
            current_count = 0

        if current_count < max_requests:
            # Increment counter
            self.redis.incr(window_key)
            # Set expiration
            self.redis.expire(window_key, window_seconds)
            return True
        else:
            return False

# Usage
def api_rate_limit(view_func):
    """Decorator for API rate limiting"""
    def wrapper(request, *args, **kwargs):
        limiter = FixedWindowRateLimiter(redis.from_url(os.environ.get('REDIS_URL')))

        client_id = get_client_id(request)

        if not limiter.is_allowed(client_id, 100, 60):  # 100 requests per minute
            return JsonResponse({
                'error': 'Rate limit exceeded',
                'limit': '100 requests per minute'
            }, status=429)

        return view_func(request, *args, **kwargs)

    return wrapper

@rate_limit
def my_api_view(request):
    """API view with rate limiting"""
    return JsonResponse({'message': 'Hello, world!'})
```

---

## 🌟 Real-World Examples

### 1. Real-Time Analytics Dashboard

```python
class AnalyticsService:
    """Real-time analytics using Redis"""

    def __init__(self):
        self.redis = redis.from_url(os.environ.get('REDIS_URL'))

    def track_page_view(self, user_id, page_url, referrer=None):
        """Track page view in real-time"""
        current_minute = int(time.time() // 60)

        # Track page views per minute
        minute_key = f"analytics:page_views:{current_minute}"
        self.redis.incr(minute_key)
        self.redis.expire(minute_key, 3600)  # Keep for 1 hour

        # Track page views per page
        page_key = f"analytics:page:{hash(page_url)}:{current_minute}"
        self.redis.incr(page_key)
        self.redis.expire(page_key, 3600)

        # Track user activity
        if user_id:
            user_key = f"analytics:user:{user_id}:activity"
            self.redis.lpush(user_key, json.dumps({
                'page': page_url,
                'timestamp': time.time(),
                'referrer': referrer
            }))
            self.redis.ltrim(user_key, 0, 100)  # Keep last 100 activities
            self.redis.expire(user_key, 86400)  # Keep for 1 day

    def get_realtime_stats(self):
        """Get real-time statistics"""
        current_minute = int(time.time() // 60)

        # Page views in current minute
        minute_key = f"analytics:page_views:{current_minute}"
        page_views = int(self.redis.get(minute_key) or 0)

        # Top pages in current minute
        pattern = f"analytics:page:*:{current_minute}"
        page_keys = self.redis.keys(pattern)

        page_stats = []
        for key in page_keys:
            count = int(self.redis.get(key) or 0)
            page_hash = key.split(':')[2]
            page_stats.append({'hash': page_hash, 'views': count})

        # Sort by views
        page_stats.sort(key=lambda x: x['views'], reverse=True)

        return {
            'page_views_this_minute': page_views,
            'top_pages': page_stats[:10],
            'timestamp': time.time()
        }

# Usage in view
def analytics_view(request):
    """Analytics dashboard endpoint"""
    analytics = AnalyticsService()

    # Track page view
    user_id = request.user.user_id if request.user.is_authenticated else None
    referrer = request.META.get('HTTP_REFERER')
    analytics.track_page_view(user_id, request.path, referrer)

    # Get real-time stats
    stats = analytics.get_real_time_stats()

    return JsonResponse(stats)
```

### 2. Caching Product Catalog

```python
class ProductCacheService:
    """Product catalog caching service"""

    def __init__(self):
        self.cache = cache
        self.redis = redis.from_url(os.environ.get('REDIS_URL'))

    def get_product_details(self, product_id):
        """Get product details with multi-level caching"""
        # L1: Check Django cache
        cache_key = f'product_details:{product_id}'
        product = self.cache.get(cache_key)

        if product:
            self.redis.incr(f'cache_hit:product_details:{product_id}')
            print("✅ Product from Django cache")
            return product

        # L2: Check Redis (fallback)
        redis_key = f'product:{product_id}'
        product_json = self.redis.get(redis_key)

        if product_json:
            product = json.loads(product_json)
            # Update Django cache
            self.cache.set(cache_key, product, timeout=300)
            self.redis.incr(f'cache_hit:product:{product_id}')
            print("✅ Product from Redis cache")
            return product

        # L3: Database
        print("📥 Product from database")
        product = Product.objects(product_id=product_id).first()
        if product:
            product_data = product.to_dict()

            # Cache at both levels
            self.cache.set(cache_key, product_data, timeout=300)  # 5 minutes
            self.redis.setex(redis_key, 300, json.dumps(product_data))

            return product_data

        return None

    def invalidate_product_cache(self, product_id):
        """Invalidate product cache when product is updated"""
        cache_key = f'product_details:{product_id}'
        redis_key = f'product:{product_id}'

        # Delete from both caches
        self.cache.delete(cache_key)
        self.redis.delete(redis_key)

        print(f"✅ Cache invalidated for product {product_id}")

    def warm_product_cache(self, product_ids):
        """Warm cache for popular products"""
        for product_id in product_ids:
            # Preload into cache
            self.get_product_details(product_id)

        print(f"✅ Warmed cache for {len(product_ids)} products")

    def get_cache_performance(self):
        """Get cache performance statistics"""
        hit_count = 0
        miss_count = 0

        # Get all cache hit keys
        hit_keys = self.redis.keys('cache_hit:product:*')

        for key in hit_keys:
            hits = int(self.redis.get(key) or 0)
            hit_count += hits

        # Estimate misses (simplified)
        total_requests = hit_count + len(hit_keys) * 2  # Rough estimate
        miss_count = total_requests - hit_count

        if total_requests > 0:
            hit_rate = (hit_count / total_requests) * 100
        else:
            hit_rate = 0

        return {
            'total_requests': total_requests,
            'cache_hits': hit_count,
            'cache_misses': miss_count,
            'hit_rate_percent': round(hit_rate, 2)
        }
```

### 3. Real-Time Notification System

```python
class NotificationService:
    """Real-time notification system using Redis pub/sub"""

    def __init__(self):
        self.redis = redis.from_url(os.environ.get('REDIS_URL'))
        self.pubsub = self.redis.pubsub()

    def publish_notification(self, channel, notification):
        """Publish notification to channel"""
        notification_data = {
            'id': str(uuid.uuid4()),
            'channel': channel,
            'message': notification['message'],
            'type': notification.get('type', 'info'),
            'data': notification.get('data', {}),
            'timestamp': time.time()
        }

        self.redis.publish(channel, json.dumps(notification_data))
        print(f"✅ Published notification to {channel}")

    def subscribe_to_notifications(self, user_id, channels):
        """Subscribe user to notification channels"""
        user_queue = f"notifications:{user_id}"

        for channel in channels:
            # Subscribe to channel
            self.redis.sadd(f"subscriptions:{user_id}", channel)

        print(f"✅ User {user_id} subscribed to channels: {channels}")

    def get_user_notifications(self, user_id):
        """Get pending notifications for user"""
        user_queue = f"notifications:{user_id}"

        # Get user's subscriptions
        subscriptions = self.redis.smembers(f"subscriptions:{user_id}")

        # Collect notifications from all subscribed channels
        notifications = []

        for channel in subscriptions:
            # Get recent messages from channel
            messages = self.redis.lrange(f"channel:{channel}", 0, 49)  # Last 50 messages
            for message in messages:
                notification = json.loads(message)
                notifications.append(notification)

        # Sort by timestamp
        notifications.sort(key=lambda x: x['timestamp'], reverse=True)

        return notifications[:20]  # Return most recent 20

# Usage in views
from django.http import JsonResponse
import json

def send_notification_view(request):
    """Send notification to users"""
    if request.method == 'POST':
        data = json.loads(request.body)

        notification_service = NotificationService()

        # Send notification to specific channel
        notification_service.publish_notification(
            channel=data['channel'],
            notification={
                'message': data['message'],
                'type': data.get('type', 'info'),
                'data': data.get('data', {})
            }
        )

        return JsonResponse({'status': 'sent'})

def get_notifications_view(request, user_id):
    """Get notifications for user"""
    notification_service = NotificationService()

    # Subscribe user to common channels
    notification_service.subscribe_to_notifications(user_id, [
        'general',
        'security',
        'updates'
    ])

    # Get notifications
    notifications = notification_service.get_user_notifications(user_id)

    return JsonResponse({'notifications': notifications})
```

### 4. Distributed Lock System

```python
class DistributedLock:
    """Distributed lock using Redis"""

    def __init__(self, redis_client):
        self.redis = redis_client

    def acquire(self, lock_key, timeout=30, retry_interval=0.1, max_retries=30):
        """
        Acquire distributed lock

        Args:
            lock_key: Unique lock identifier
            timeout: Lock timeout in seconds
            retry_interval: Time between retries
            max_retries: Maximum number of retries

        Returns:
            Lock object if acquired, None otherwise
        """
        lock_value = str(uuid.uuid4())
        end_time = time.time() + (retry_interval * max_retries)

        while time.time() < end_time:
            # Try to acquire lock
            if self.redis.set(lock_key, lock_value, nx=True, ex=timeout):
                return DistributedLockInstance(self.redis, lock_key, lock_value)

            # Wait before retrying
            if retry_interval > 0:
                time.sleep(retry_interval)

        return None

class DistributedLockInstance:
    """Distributed lock instance"""

    def __init__(self, redis_client, lock_key, lock_value):
        self.redis = redis_client
        self.lock_key = lock_key
        self.lock_value = lock_value
        self.acquired_at = time.time()

    def release(self):
        """Release the lock"""
        current_value = self.redis.get(self.lock_key)

        if current_value == self.lock_value:
            self.redis.delete(self.lock_key)
            return True
        else:
            # Lock was acquired by someone else
            return False

    def extend(self, additional_time=30):
        """Extend lock timeout"""
        self.redis.expire(self.lock_key, additional_time)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.release()

# Usage example
def expensive_operation(user_id):
    """Expensive operation with distributed lock"""
    redis_client = redis.from_url(os.environ.get('REDIS_URL'))
    lock_manager = DistributedLock(redis_client)

    lock_key = f"expensive_op:{user_id}"

    with lock_manager.acquire(lock_key, timeout=60) as lock:
        if not lock:
            return {'error': 'Operation already in progress'}

        # Perform expensive operation
        time.sleep(5)  # Simulate expensive operation

        return {'status': 'completed', 'result': 'success'}
```

---

## 🎯 Summary

### What You Learned:

1. **Redis Basics**: In-memory data structure store
2. **ElastiCache**: Managed Redis service from AWS
3. **Data Types**: Strings, Hashes, Lists, Sets, Sorted Sets
4. **Caching Strategies**: Cache-aside, Write-through, Write-behind
5. **Session Management**: Storing user sessions in Redis
6. **Rate Limiting**: Token bucket and fixed window algorithms
7. **Advanced Features**: Pub/sub, distributed locks, real-time analytics

### Key Benefits of Redis/ElastiCache:

- **Lightning Fast**: In-memory operations
- **Flexible Data Types**: More than just key-value
- **Scalable**: Automatic scaling with ElastiCache
- **Reliable**: Built-in replication and failover
- **Feature Rich**: Pub/sub, transactions, Lua scripting
- **Easy Integration**: Works with all major frameworks

### When to Use Redis:

✅ **Perfect for:**
- Caching frequently accessed data
- Session storage
- Real-time analytics
- Rate limiting
- Leaderboards and scoring
- Pub/sub messaging
- Rate limiting
- Job queues

❌ **Not ideal for:**
- Large binary objects
- Complex transactions
- Full-text search
- Graph queries
- Long-term data storage (use database instead)

### Performance Tips:

1. **Use appropriate data types** for your use case
2. **Set appropriate TTLs** to prevent memory bloat
3. **Use connection pooling** for high-throughput applications
4. **Monitor memory usage** and adjust cluster size
5. **Use pipelining** for batch operations

### Next Steps:

1. **Practice**: Build applications with Redis
2. **Experiment**: Try different data types and patterns
3. **Monitor**: Set up CloudWatch metrics for ElastiCache
4. **Optimize**: Tune your cache keys and TTLs
5. **Scale**: Learn about clustering and sharding

---

**🎉 Congratulations! You now understand Redis/ElastiCache from beginner to advanced level!**

*Next Tutorial: [05_SECRETS_MANAGER_TUTORIAL.md](./05_SECRETS_MANAGER_TUTORIAL.md)*