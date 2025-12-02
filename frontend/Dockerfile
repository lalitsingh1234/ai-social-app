FROM node:18-alpine

WORKDIR /app

# Install dependencies
COPY frontend/package.json frontend/package-lock.json* ./
RUN npm install --no-audit --no-fund

# copy source
COPY frontend ./

EXPOSE 5173

# Run Vite in host mode so it is accessible from host machine
CMD ["sh", "-c", "npm run dev -- --host 0.0.0.0"]
