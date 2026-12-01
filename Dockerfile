
FROM eclipse-temurin:17-jdk-alpine
COPY . /app
WORKDIR /app
RUN javac Main.java
CMD ["java", "Main"]
