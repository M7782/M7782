FROM node:18
WORKDIR /workspace/frontend
COPY package.json package-lock.json* ./
RUN npm install
COPY . .
CMD ["npm", "run", "dev"]
