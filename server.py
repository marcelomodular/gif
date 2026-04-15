#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Servidor Flask para criar GIFs usando FFmpeg
Estilo anos 90 - GIF Animator PRO
"""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import subprocess
import os
import shutil
import tempfile
import re
from pathlib import Path

app = Flask(__name__)
CORS(app)  # Permite conexão do HTML

# Configurações
UPLOAD_FOLDER = tempfile.mkdtemp()
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB max

def check_ffmpeg():
    """Verifica se FFmpeg está instalado"""
    try:
        result = subprocess.run(['ffmpeg', '-version'], capture_output=True, text=True)
        version = result.stdout.split('\n')[0]
        return version
    except FileNotFoundError:
        return None

@app.route('/health', methods=['GET'])
def health_check():
    """Endpoint para verificar status do servidor"""
    ffmpeg_version = check_ffmpeg()
    return jsonify({
        'status': 'online',
        'ffmpeg_version': ffmpeg_version if ffmpeg_version else 'FFmpeg não encontrado!',
        'server': 'GIF Animator PRO - Python Edition'
    })

@app.route('/create_gif', methods=['POST'])
def create_gif():
    """Endpoint principal para criar GIF"""
    try:
        # Verificar FFmpeg
        if not check_ffmpeg():
            return jsonify({'error': 'FFmpeg não está instalado!'}), 500
        
        # Receber parâmetros
        fps = request.form.get('fps', 144, type=int)
        width = request.form.get('width', 800, type=int)
        quality = request.form.get('quality', 'medium')
        loop = request.form.get('loop', 'true') == 'true'
        speed = request.form.get('speed', 'normal')
        
        # Receber frames
        files = request.files.getlist('frames')
        
        if not files:
            return jsonify({'error': 'Nenhum frame enviado!'}), 400
        
        # Criar diretório temporário
        temp_dir = tempfile.mkdtemp()
        
        try:
            # Salvar frames ordenados
            frame_files = []
            for idx, file in enumerate(files):
                # Ordenar por nome
                ext = Path(file.filename).suffix
                frame_name = f"frame_{idx:05d}{ext}"
                frame_path = os.path.join(temp_dir, frame_name)
                file.save(frame_path)
                frame_files.append(frame_path)
            
            # Ordenar frames por nome (numérico)
            frame_files.sort()
            
            # Configurar velocidade
            speed_factor = 1.0
            if speed == 'fast':
                speed_factor = 2.0
            elif speed == 'slow':
                speed_factor = 0.5
            
            actual_fps = int(fps * speed_factor)
            
            # Construir comando FFmpeg
            frame_pattern = os.path.join(temp_dir, "frame_%05d.png")
            
            # Escala e filtros
            scale_filter = ""
            if width > 0:
                scale_filter = f",scale={width}:-1:flags=lanczos"
            
            # GIF de saída
            output_gif = os.path.join(temp_dir, "output.gif")
            
            if quality == 'high':
                # Método de alta qualidade com paleta
                # Primeiro, gerar paleta
                palette_cmd = [
                    'ffmpeg',
                    '-framerate', str(actual_fps),
                    '-i', frame_pattern,
                    '-vf', f"fps={actual_fps}{scale_filter},palettegen=stats_mode=diff",
                    '-y',
                    os.path.join(temp_dir, 'palette.png')
                ]
                
                result = subprocess.run(palette_cmd, capture_output=True, text=True)
                
                if result.returncode != 0:
                    return jsonify({'error': f'Erro ao gerar paleta: {result.stderr}'}), 500
                
                # Gerar GIF com paleta
                gif_cmd = [
                    'ffmpeg',
                    '-framerate', str(actual_fps),
                    '-i', frame_pattern,
                    '-i', os.path.join(temp_dir, 'palette.png'),
                    '-lavfi', f"fps={actual_fps}{scale_filter}[x];[x][1:v]paletteuse",
                    '-y',
                    output_gif
                ]
                
                if not loop:
                    gif_cmd.extend(['-loop', '0'])
                    
            elif quality == 'medium':
                # Qualidade média
                gif_cmd = [
                    'ffmpeg',
                    '-framerate', str(actual_fps),
                    '-i', frame_pattern,
                    '-vf', f"fps={actual_fps}{scale_filter},split[s0][s1];[s0]palettegen[p];[s1][p]paletteuse",
                    '-y',
                    output_gif
                ]
                
                if not loop:
                    gif_cmd.extend(['-loop', '0'])
                    
            else:  # low quality
                # Baixa qualidade, mais rápido
                gif_cmd = [
                    'ffmpeg',
                    '-framerate', str(actual_fps),
                    '-i', frame_pattern,
                    '-vf', f"fps={actual_fps}{scale_filter}",
                    '-y',
                    output_gif
                ]
                
                if not loop:
                    gif_cmd.extend(['-loop', '0'])
            
            # Executar FFmpeg
            result = subprocess.run(gif_cmd, capture_output=True, text=True)
            
            if result.returncode != 0:
                return jsonify({'error': f'Erro no FFmpeg: {result.stderr}'}), 500
            
            # Verificar se o GIF foi criado
            if not os.path.exists(output_gif):
                return jsonify({'error': 'GIF não foi gerado!'}), 500
            
            # Enviar arquivo
            return send_file(
                output_gif,
                mimetype='image/gif',
                as_attachment=True,
                download_name=f'animation_{fps}fps.gif'
            )
            
        finally:
            # Limpar arquivos temporários
            shutil.rmtree(temp_dir, ignore_errors=True)
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/ffmpeg_info', methods=['GET'])
def ffmpeg_info():
    """Retorna informações do FFmpeg"""
    try:
        result = subprocess.run(['ffmpeg', '-version'], capture_output=True, text=True)
        return jsonify({
            'version': result.stdout.split('\n')[0],
            'formats': 'GIF, PNG, JPG, BMP, TIFF'
        })
    except:
        return jsonify({'error': 'FFmpeg não encontrado'}), 404

if __name__ == '__main__':
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║     🎬 GIF Animator PRO - Servidor Python + FFmpeg      ║
    ║                                                          ║
    ║  Verificando FFmpeg...                                  ║
    ╚══════════════════════════════════════════════════════════╝
    """)
    
    ffmpeg_check = check_ffmpeg()
    if ffmpeg_check:
        print(f"✅ {ffmpeg_check}")
        print(f"✅ Servidor rodando em: http://localhost:5000")
        print(f"✅ Abra o arquivo HTML no navegador")
        print(f"✅ Pressione CTRL+C para parar o servidor\n")
        app.run(host='localhost', port=5000, debug=True, threaded=True)
    else:
        print("❌ FFMPEG NÃO ENCONTRADO!")
        print("\n📥 Instale o FFmpeg:")
        print("   Windows: https://ffmpeg.org/download.html")
        print("   Linux: sudo apt-get install ffmpeg")
        print("   Mac: brew install ffmpeg")
        print("\n📦 Depois instale as dependências Python:")
        print("   pip install flask flask-cors")