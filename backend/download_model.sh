#!/bin/bash

# Create models directory if it doesn't exist
mkdir -p models

# Start a temporary Ollama container to download the model
docker run --name temp-ollama -d ollama/ollama
echo "Waiting for Ollama to start..."
sleep 5

# Pull the model
MODEL_NAME="deepseek-r1:7b"
echo "Downloading ${MODEL_NAME} model..."
docker exec temp-ollama ollama pull $MODEL_NAME

# Copy all necessary files
echo "Copying model files to local directory..."
docker cp temp-ollama:/root/.ollama/models/. ./models/

# Save model information
echo "Saving model metadata..."
docker exec temp-ollama ollama list > ./models/model_info.txt

# Clean up
echo "Cleaning up..."
docker stop temp-ollama
docker rm temp-ollama

echo "Model downloaded and copied to ./models directory"