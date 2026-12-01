FROM eclipse-temurin:17-jdk-alpine
COPY . /app
WORKDIR /app
CMD ["./gradlew", "run"]
