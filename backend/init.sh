#!/bin/bash

docker-compose ollama up -d

docker exec ollama ollama pull deepseek-r1:7b

docker-compose down
