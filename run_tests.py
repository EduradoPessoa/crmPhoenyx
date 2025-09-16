#!/usr/bin/env python3
"""
Script para executar a suíte de testes do crmPhoenyx

Este script facilita a execução dos testes com diferentes opções:
- Executar todos os testes
- Executar testes específicos por módulo
- Gerar relatórios de cobertura
- Executar testes com diferentes níveis de verbosidade
"""

import os
import sys
import subprocess
import argparse
from pathlib import Path


def run_command(command, description):
    """Executa um comando e exibe o resultado"""
    print(f"\n{'='*60}")
    print(f"🔄 {description}")
    print(f"{'='*60}")
    
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(result.stdout)
        if result.stderr:
            print(f"⚠️  Avisos: {result.stderr}")
        print(f"✅ {description} - Concluído com sucesso!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro ao executar: {description}")
        print(f"Código de saída: {e.returncode}")
        print(f"Stdout: {e.stdout}")
        print(f"Stderr: {e.stderr}")
        return False


def install_dependencies():
    """Instala as dependências de teste"""
    return run_command(
        "pip install -r requirements-test.txt",
        "Instalando dependências de teste"
    )


def run_all_tests(verbose=False, coverage=False):
    """Executa todos os testes"""
    command = "pytest tests/"
    
    if verbose:
        command += " -v"
    
    if coverage:
        command += " --cov=. --cov-report=html --cov-report=term-missing"
    
    return run_command(command, "Executando todos os testes")


def run_specific_tests(module, verbose=False):
    """Executa testes de um módulo específico"""
    test_file = f"tests/test_{module}.py"
    
    if not os.path.exists(test_file):
        print(f"❌ Arquivo de teste não encontrado: {test_file}")
        return False
    
    command = f"pytest {test_file}"
    
    if verbose:
        command += " -v"
    
    return run_command(command, f"Executando testes do módulo {module}")


def run_tests_by_marker(marker, verbose=False):
    """Executa testes por marcador (marker)"""
    command = f"pytest -m {marker} tests/"
    
    if verbose:
        command += " -v"
    
    return run_command(command, f"Executando testes marcados com '{marker}'")


def generate_coverage_report():
    """Gera relatório de cobertura detalhado"""
    commands = [
        ("pytest tests/ --cov=. --cov-report=html --cov-report=xml --cov-report=term", 
         "Gerando relatório de cobertura"),
        ("echo 'Relatório HTML gerado em: htmlcov/index.html'", 
         "Informações do relatório")
    ]
    
    success = True
    for command, description in commands:
        if not run_command(command, description):
            success = False
    
    return success


def run_performance_tests():
    """Executa testes de performance"""
    return run_command(
        "pytest tests/ -m performance --benchmark-only",
        "Executando testes de performance"
    )


def run_integration_tests():
    """Executa testes de integração"""
    return run_command(
        "pytest tests/ -m integration",
        "Executando testes de integração"
    )


def run_unit_tests():
    """Executa apenas testes unitários"""
    return run_command(
        "pytest tests/ -m 'not integration and not performance'",
        "Executando testes unitários"
    )


def check_test_environment():
    """Verifica se o ambiente de teste está configurado corretamente"""
    print("\n🔍 Verificando ambiente de teste...")
    
    # Verificar se os arquivos necessários existem
    required_files = [
        'pytest.ini',
        'requirements-test.txt',
        'tests/conftest.py'
    ]
    
    missing_files = []
    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    if missing_files:
        print(f"❌ Arquivos necessários não encontrados: {', '.join(missing_files)}")
        return False
    
    # Verificar se o diretório de testes existe
    if not os.path.exists('tests'):
        print("❌ Diretório 'tests' não encontrado")
        return False
    
    # Verificar arquivos de teste
    test_files = list(Path('tests').glob('test_*.py'))
    if not test_files:
        print("❌ Nenhum arquivo de teste encontrado")
        return False
    
    print(f"✅ Ambiente de teste configurado corretamente")
    print(f"📁 Arquivos de teste encontrados: {len(test_files)}")
    for test_file in test_files:
        print(f"   - {test_file.name}")
    
    return True


def main():
    """Função principal"""
    parser = argparse.ArgumentParser(
        description="Script para executar testes do crmPhoenyx",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos de uso:
  python run_tests.py --all                    # Executa todos os testes
  python run_tests.py --all --coverage         # Executa todos os testes com cobertura
  python run_tests.py --module auth            # Executa testes de autenticação
  python run_tests.py --module users --verbose # Executa testes de usuários com verbosidade
  python run_tests.py --marker unit            # Executa testes unitários
  python run_tests.py --coverage-only          # Gera apenas relatório de cobertura
  python run_tests.py --check                  # Verifica ambiente de teste
        """
    )
    
    parser.add_argument('--all', action='store_true', help='Executa todos os testes')
    parser.add_argument('--module', type=str, help='Executa testes de um módulo específico (auth, users, leads, etc.)')
    parser.add_argument('--marker', type=str, help='Executa testes por marcador (unit, integration, performance)')
    parser.add_argument('--coverage', action='store_true', help='Inclui relatório de cobertura')
    parser.add_argument('--coverage-only', action='store_true', help='Gera apenas relatório de cobertura')
    parser.add_argument('--verbose', '-v', action='store_true', help='Execução verbosa')
    parser.add_argument('--install-deps', action='store_true', help='Instala dependências de teste')
    parser.add_argument('--check', action='store_true', help='Verifica ambiente de teste')
    parser.add_argument('--performance', action='store_true', help='Executa testes de performance')
    parser.add_argument('--integration', action='store_true', help='Executa testes de integração')
    parser.add_argument('--unit', action='store_true', help='Executa apenas testes unitários')
    
    args = parser.parse_args()
    
    # Se nenhum argumento for fornecido, mostra ajuda
    if len(sys.argv) == 1:
        parser.print_help()
        return
    
    print("🧪 crmPhoenyx - Suíte de Testes")
    print("=" * 40)
    
    success = True
    
    # Verificar ambiente se solicitado
    if args.check:
        success = check_test_environment()
        if not success:
            sys.exit(1)
        return
    
    # Instalar dependências se solicitado
    if args.install_deps:
        success = install_dependencies()
        if not success:
            sys.exit(1)
    
    # Verificar ambiente antes de executar testes
    if not check_test_environment():
        print("\n❌ Ambiente de teste não está configurado corretamente")
        print("💡 Execute: python run_tests.py --install-deps")
        sys.exit(1)
    
    # Executar testes baseado nos argumentos
    if args.coverage_only:
        success = generate_coverage_report()
    elif args.all:
        success = run_all_tests(verbose=args.verbose, coverage=args.coverage)
    elif args.module:
        success = run_specific_tests(args.module, verbose=args.verbose)
    elif args.marker:
        success = run_tests_by_marker(args.marker, verbose=args.verbose)
    elif args.performance:
        success = run_performance_tests()
    elif args.integration:
        success = run_integration_tests()
    elif args.unit:
        success = run_unit_tests()
    else:
        print("❌ Nenhuma opção de teste especificada")
        parser.print_help()
        sys.exit(1)
    
    # Gerar relatório de cobertura se solicitado
    if args.coverage and not args.coverage_only:
        print("\n📊 Gerando relatório de cobertura adicional...")
        generate_coverage_report()
    
    if success:
        print("\n🎉 Todos os testes foram executados com sucesso!")
        if args.coverage or args.coverage_only:
            print("📊 Relatório de cobertura disponível em: htmlcov/index.html")
    else:
        print("\n❌ Alguns testes falharam. Verifique os logs acima.")
        sys.exit(1)


if __name__ == '__main__':
    main()