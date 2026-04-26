# Etapa 1: Construcción de la aplicación Angular
FROM node:18-alpine AS build
WORKDIR /app

# Copiar los archivos de configuración de dependencias
COPY package*.json ./

# Instalar dependencias
RUN npm install --legacy-peer-deps

# Copiar el resto del código fuente
COPY . .

# Generar los estáticos de producción
RUN npm run build -- --configuration production

# Etapa 2: Servidor web con Nginx
FROM nginx:alpine

# Copiar los estáticos compilados desde la etapa anterior
COPY --from=build /app/dist/frontend-angular /usr/share/nginx/html

# Copiar configuración personalizada de Nginx
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Exponer el puerto 80
EXPOSE 80

# Nginx ya tiene un CMD por defecto que inicia el servicio
CMD ["nginx", "-g", "daemon off;"]