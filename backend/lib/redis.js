const { createClient } = require('redis');

class RedisClient {
  constructor() {
    this.client = null;
    this.isConnected = false;
  }

  async connect() {
    try {
      this.client = createClient({
        url: process.env.REDIS_URL || 'redis://localhost:6379'
      });

      this.client.on('error', (err) => {
        console.error('Redis Client Error:', err);
        this.isConnected = false;
      });

      this.client.on('connect', () => {
        console.log('Redis Client Connected');
        this.isConnected = true;
      });

      await this.client.connect();
      return this.client;
    } catch (error) {
      console.error('Failed to connect to Redis:', error);
      throw error;
    }
  }

  async disconnect() {
    if (this.client) {
      await this.client.disconnect();
      this.isConnected = false;
    }
  }

  async set(key, value, expireInSeconds = null) {
    if (!this.isConnected) {
      await this.connect();
    }
    
    if (expireInSeconds) {
      return await this.client.setEx(key, expireInSeconds, JSON.stringify(value));
    }
    return await this.client.set(key, JSON.stringify(value));
  }

  async get(key) {
    if (!this.isConnected) {
      await this.connect();
    }
    
    const value = await this.client.get(key);
    return value ? JSON.parse(value) : null;
  }

  async del(key) {
    if (!this.isConnected) {
      await this.connect();
    }
    
    return await this.client.del(key);
  }

  async exists(key) {
    if (!this.isConnected) {
      await this.connect();
    }
    
    return await this.client.exists(key);
  }

  async lpush(key, value) {
    if (!this.isConnected) {
      await this.connect();
    }
    
    return await this.client.lPush(key, JSON.stringify(value));
  }

  async lrange(key, start = 0, stop = -1) {
    if (!this.isConnected) {
      await this.connect();
    }
    
    const values = await this.client.lRange(key, start, stop);
    return values.map(v => JSON.parse(v));
  }

  async hset(key, field, value) {
    if (!this.isConnected) {
      await this.connect();
    }
    
    return await this.client.hSet(key, field, JSON.stringify(value));
  }

  async hget(key, field) {
    if (!this.isConnected) {
      await this.connect();
    }
    
    const value = await this.client.hGet(key, field);
    return value ? JSON.parse(value) : null;
  }

  async hgetall(key) {
    if (!this.isConnected) {
      await this.connect();
    }
    
    const hash = await this.client.hGetAll(key);
    const result = {};
    for (const [field, value] of Object.entries(hash)) {
      result[field] = JSON.parse(value);
    }
    return result;
  }
}

// Singleton instance
const redisClient = new RedisClient();

module.exports = redisClient;
