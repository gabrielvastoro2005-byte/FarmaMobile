from pathlib import Path
import re
import sys
base=Path(sys.argv[1] if len(sys.argv) > 1 else 'work/curso-backend')
p=base/'pom.xml'
s=p.read_text(encoding='utf8')
if '<artifactId>h2</artifactId>' not in s:
 s=s.replace('<dependencies>', '''<dependencies>
        <dependency>
            <groupId>com.h2database</groupId>
            <artifactId>h2</artifactId>
            <scope>runtime</scope>
        </dependency>''',1)
p.write_text(s,encoding='utf8')
resources=base/'src/main/resources'
migrations=resources/'db/migration'
local=resources/'db/laboratorio'
local.mkdir(parents=True,exist_ok=True)
for f in migrations.glob('*.sql'):
    s=f.read_text(encoding='utf8')
    s=re.sub(r'(?im)^(create\s+unique\s+index\s+\S+\s+on\s+(\w+)\s*\(upper\((\w+)\)\)\s*;)',lambda m: f"alter table {m[2]} add column {m[3]}_normalizado varchar(255) generated always as (upper({m[3]}));\ncreate unique index ux_lab_{m[2]}_{m[3]} on {m[2]} ({m[3]}_normalizado);",s)
    s=re.sub(r'(?i)(varchar2\(\d+)\s+char\)',r'\1)',s)
    s=re.sub(r'(?i)\bsystimestamp\b','CURRENT_TIMESTAMP',s)
    (local/f.name).write_text(s,encoding='utf8')
(resources/'application-laboratorio.yaml').write_text("""server:
  address: 127.0.0.1
  port: 8080
spring:
  datasource:
    url: jdbc:h2:mem:pharmalab;MODE=Oracle;DB_CLOSE_DELAY=-1
    driver-class-name: org.h2.Driver
    username: sa
    password: ""
  jpa:
    database-platform: org.hibernate.dialect.H2Dialect
    hibernate:
      ddl-auto: none
  flyway:
    enabled: true
    locations: classpath:db/laboratorio
springdoc:
  swagger-ui:
    path: /swagger-ui.html
app:
  cors:
    allowed-origins: http://localhost:8080
  jwt:
    secret: ${PHARMALAB_JWT_SECRET}
    expiracion-minutos: ${PHARMALAB_EXPIRACION:60}
""",encoding='utf8')
