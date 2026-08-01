# Multi-stage: build the Spring Boot jar, then run it.
FROM maven:3.9-eclipse-temurin-21 AS build
WORKDIR /src
COPY pom.xml .
RUN mvn -q -B dependency:go-offline
COPY src ./src
RUN mvn -q -B -Dmaven.test.skip=true package

FROM eclipse-temurin:21-jre
WORKDIR /app
COPY --from=build /src/target/dcas_banking_system-0.0.1-SNAPSHOT.jar app.jar
# DCAS_ENCRYPTION_KEY MUST be provided at runtime (see .env.example); boot fails fast otherwise.
EXPOSE 8443
ENTRYPOINT ["java","-jar","app.jar"]
