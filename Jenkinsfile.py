pipeline {
agent any
environment {
AV_TEST_DIR = "${WORKSPACE}/av-testing"
RESULTS_DIR = "${WORKSPACE}/test-results"
}
stages {
stage('Setup') {
steps {
script {
sh 'rm -rf ${AV_TEST_DIR} ${RESULTS_DIR}'
sh 'mkdir -p ${AV_TEST_DIR} ${RESULTS_DIR}'
}
}
}
stage('Content Preparation') {
steps {
script {
sh '''
cd ${AV_TEST_DIR}
ffmpeg -f lavfi -i testsrc=duration=30:size=1920x1080:rate=30 \\
-f lavfi -i sine=frequency=1000:duration=30 \\
-c:v libx264 -c:a aac test_source.mp4
python3 ${WORKSPACE}/automation/scripts/batch_processor.py \\
${AV_TEST_DIR} ${AV_TEST_DIR}/processed
'''
}
}
}
stage('Quality Analysis') {
parallel {
stage('Video Quality') {
steps {
script {
sh '''
cd ${AV_TEST_DIR}
for file in processed/*.mp4; do
ffprobe -v quiet -print_format json \\
-show_format -show_streams "$file" \\
> "${RESULTS_DIR}/$(basename $file .mp4)_info.json"
done
'''
}
}
}
stage('Web Compatibility') {
steps {
script {
sh '''
python3 web_video_tester.py --headless \\
--url "file://${AV_TEST_DIR}/test_source.mp4"
mv web_video_test_report.json ${RESULTS_DIR}/
'''
}
}
}
}
}
}
}
