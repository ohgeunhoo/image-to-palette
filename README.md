# Image to Palette

사진에서 PPT에 사용할 색상 조합을 찾아주는 간단한 웹앱입니다.

PPT를 만들 때 사진과 어울리는 배경색이나 글자색을 고르기 어려운 경우가 있어 만들었습니다. 원하는 사진을 올리면 대표 색상과 밝기를 분석하고, 배경·글자·강조 색상을 추천합니다. 색상 코드와 미리보기를 보고 활용할 수 있습니다.

## 주요 기능

1. JPG/PNG 이미지 업로드
2. OpenCV K-means 기반 대표 색상 추출 및 비율 추정
3. 이미지 평균 밝기 분석
4. 대비율을 고려한 배경·제목·강조 색상 추천
5. PPT 표지 스타일의 색상 적용 미리보기 및 팔레트 PNG 저장

> 색상 추천은 대표 색상과 대비율에 기반한 **규칙 기반 추천**입니다. 인공지능이 디자인의 미적 적합성을 판별하는 기능은 아닙니다. 단색 이미지의 경우 5개 미만의 색상이 나올 수 있습니다.

## 실행 방법

웹앱 바로 사용하기: https://image-to-palette-geunhoo.streamlit.app/


Python 3.10 이상 권장

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

명령어 실행 후 표시되는 로컬 URL(일반적으로 `http://localhost:8501`)을 브라우저에서 열고 이미지를 업로드합니다. 별도 API 키가 필요하지 않습니다.

## 주요 파일

- `app.py`: Streamlit 웹 화면 및 PNG 다운로드 기능
- `palette.py`: 색상 추출, 밝기·대비 분석, 디자인 색상 추천, 이미지 생성
- `requirements.txt`: 설치할 라이브러리 목록
- `examples/sample.png`: 테스트용 예시 이미지
- `examples/sample_palette.png`: 예시 이미지의 분석 결과
- `examples/sample_slide.png`: 예시 색상으로 만든 슬라이드 미리보기

## 사용 패키지

- Python 3
- `streamlit`: 웹앱 화면
- `opencv-python-headless` (`cv2`): 이미지 크기 조정, K-means 색상 군집화, 밝기 분석
- `numpy`: 픽셀 배열 및 수치 계산
- `Pillow`: 이미지 입출력, 결과 이미지 생성

설치 가능한 버전 범위는 `requirements.txt`에 명시했습니다. 설치 시 사용한 패키지의 버전은 환경에 따라 다를 수 있습니다.

## 실행 예시

테스트용 컬러 이미지:

![예시 사진](examples/sample.png)

대표 색상 분석 및 HEX 코드:

![컬러 팔레트](examples/sample_palette.png)

PPT 슬라이드 색상 적용 미리보기:

![슬라이드 미리보기](examples/sample_slide.png)

## 작동 원리

OpenCV의 `kmeans` 기능으로 사진을 비슷한 색상끼리 묶어 대표 색상 최대 5개를 구합니다. 그다음 색상의 밝기와 글자 대비를 비교해 배경·글자·강조 색상을 정합니다. 글자가 잘 안 보일 것 같은 조합에서는 어두운색이나 흰색 글자를 사용합니다.

## 테스트

제공한 예시 이미지로 대표 색상 추출과 결과 PNG 생성을 확인했습니다. 단색 이미지와 아주 작은 이미지도 색상 분석 함수로 확인했습니다. 코드 문법 검사를 통과했습니다. 로컬 Streamlit 앱에서 사진 업로드와 색상 분석, PPT 미리보기가 표시되는 것을 확인했습니다. PNG 다운로드 버튼은 별도 확인이 필요합니다.

## 참고 자료

- [OpenCV K-means Clustering](https://docs.opencv.org/4.x/d1/d5c/tutorial_py_kmeans_opencv.html)
- [Streamlit documentation](https://docs.streamlit.io/)
- [Pillow documentation](https://pillow.readthedocs.io/)
- [WCAG contrast ratio](https://www.w3.org/WAI/WCAG21/Understanding/contrast-minimum.html)

본 프로젝트는 위 오픈소스 라이브러리를 사용하여 작성했습니다. 예제용 이미지는 프로젝트 내에서 직접 생성한 샘플입니다.

## 라이선스

이 프로젝트의 작성 코드는 MIT License에 따라 사용할 수 있습니다. 사용한 라이브러리는 각각의 라이선스를 따릅니다.
