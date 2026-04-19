"""Entry point for CLI commands"""

import argparse
import logging
import sys

from app.utils.bootstrap import PersonaBootstrapper, ConfigHelper, LoggerSetup
from config.settings import get_settings

# Setup logging
logger = LoggerSetup.setup()


def cli_bootstrap(args):
    """Bootstrap command"""
    bootstrapper = PersonaBootstrapper()
    
    if args.github_user:
        bootstrapper.add_github_content(args.github_user)
    elif args.manual:
        bootstrapper.add_manual_chunks(args.manual)
    else:
        print("Please specify --github-user or --manual")
        return
    
    summary = bootstrapper.get_summary()
    print("\n✓ Bootstrap complete!")
    print(f"Summary: {summary}")


def cli_config(args):
    """Configuration management command"""
    if args.validate:
        if ConfigHelper.validate_user_config():
            print("✓ Configuration valid")
        else:
            print("✗ Configuration invalid")
            sys.exit(1)
    elif args.create_example:
        ConfigHelper.create_example_config()
        print("✓ Example configuration created")


def cli_run(args):
    """Run command"""
    from app.main import DigitalTwinApp
    
    app = DigitalTwinApp()
    
    if args.demo:
        print("🚀 Running demo convergence...")
        app.run_demo()
    else:
        print("Starting full system...")
        import asyncio
        asyncio.run(app.start())


def main():
    parser = argparse.ArgumentParser(
        description="Digital Twin Professional Proxy CLI"
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Command to run')
    
    # Bootstrap command
    bootstrap_parser = subparsers.add_parser('bootstrap', help='Bootstrap Persona Index')
    bootstrap_parser.add_argument('--github-user', help='GitHub username')
    bootstrap_parser.add_argument('--manual', help='Path to manual chunks file')
    bootstrap_parser.set_defaults(func=cli_bootstrap)
    
    # Config command
    config_parser = subparsers.add_parser('config', help='Configuration management')
    config_parser.add_argument('--validate', action='store_true', help='Validate configuration')
    config_parser.add_argument('--create-example', action='store_true', help='Create example config')
    config_parser.set_defaults(func=cli_config)
    
    # Run command
    run_parser = subparsers.add_parser('run', help='Run the system')
    run_parser.add_argument('--demo', action='store_true', help='Run demo mode')
    run_parser.set_defaults(func=cli_run)
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    try:
        args.func(args)
    except Exception as e:
        logger.error(f"Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
