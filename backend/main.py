# 1. 라이브러리 불러오기
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.routers import teams
from backend.routers import pitchers


# 2. FastAPI 애플리케이션 생성
app = FastAPI(
    title="KBO Baseball Analytics API",
    description="KBO 야구 데이터 분석 플랫폼 백엔드",
    version="1.0.0"
)


# 3. 프론트엔드 접근 허용 주소
origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173"
]


# 4. CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"]
)


# 5. API 라우터 등록
app.include_router(teams.router)
app.include_router(pitchers.router)


# 6. 서버 연결 확인
@app.get("/")
def root():

    return {
        "message": "KBO Baseball Analytics API",
        "status": "running"
    }