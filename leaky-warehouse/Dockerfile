# The Leaky Warehouse - web challenge
FROM node:18-alpine

WORKDIR /usr/src/app

COPY src/package*.json ./
RUN npm install --production

COPY src/app.js .
COPY src/public ./public

EXPOSE 4648

CMD ["node", "app.js"]
