# Use the official Nginx image for static web serving
FROM nginx:alpine

# Copy the build output to replace the default Nginx contents
COPY . /usr/share/nginx/html

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]