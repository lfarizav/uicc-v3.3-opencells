# Makefile for UICC card programming tools
# Targets:
#   make all              - Build both program_uicc and program_uicc_pcsc (default)
#   make program_uicc     - Build for serial card readers
#   make program_uicc_pcsc - Build for USB PC/SC card readers
#   make install-deps     - Install required dependencies
#   make clean            - Remove compiled binaries

.PHONY: all install-deps clean check-deps help

# Default target
all: check-deps program_uicc program_uicc_pcsc
	@echo ""
	@echo "=========================================="
	@echo "Build complete!"
	@echo "=========================================="
	@echo "GUI Application (Recommended for beginners):"
	@echo "  ./run_gui.sh"
	@echo ""
	@echo "Command Line - USB card reader:"
	@echo "  ./run_pcsc.sh"
	@echo ""
	@echo "Command Line - Manual:"
	@echo "  sudo systemctl stop pcscd.socket pcscd.service"
	@echo "  sudo ./program_uicc_pcsc"
	@echo ""
	@echo "For serial card readers:"
	@echo "  sudo ./program_uicc --port /dev/ttyUSB0"
	@echo "=========================================="

help:
	@echo "UICC Card Programming Tools - Build Targets:"
	@echo ""
	@echo "Build Commands:"
	@echo "  make all              - Build both program_uicc and program_uicc_pcsc (default)"
	@echo "  make program_uicc     - Build for serial card readers"
	@echo "  make program_uicc_pcsc - Build for USB PC/SC card readers"
	@echo "  make install-deps     - Install required dependencies"
	@echo "  make clean            - Remove compiled binaries"
	@echo ""
	@echo "Docker Commands:"
	@echo "  make docker-build     - Build Docker images"
	@echo "  make docker-up        - Start containers (builds binary first)"
	@echo "  make docker-down      - Stop and remove containers"
	@echo "  make docker-restart   - Restart containers"
	@echo "  make docker-logs      - View container logs (follow mode)"
	@echo "  make docker-status    - Check container status and health"
	@echo "  make docker-clean     - Remove containers, volumes, and images"
	@echo "  make docker-shell-backend  - Access backend container shell"
	@echo "  make docker-shell-frontend - Access frontend container shell"
	@echo ""
	@echo "Debian Package Commands:"
	@echo "  make deb              - Build standard .deb package"
	@echo "  make deb-protected    - Build protected .deb (stripped binary + bytecode)"
	@echo "  make deb-install      - Install the built .deb package"
	@echo "  make deb-clean        - Remove build artifacts and .deb files"
	@echo ""
	@echo "GUI Application:"
	@echo "  ./run_gui.sh          - Launch graphical user interface"
	@echo ""
	@echo "Web Application (Docker):"
	@echo "  make docker-up        - Start complete web stack"
	@echo "  Open: http://localhost:8501 (Frontend)"
	@echo "  Open: http://localhost:9000/docs (API Docs)"
	@echo ""
	@echo "After installation, remember to stop pcscd for USB readers:"
	@echo "  sudo systemctl stop pcscd.socket pcscd.service"

# Check if dependencies are installed
check-deps:
	@which g++ > /dev/null 2>&1 || (echo "Error: g++ not found. Run 'make install-deps' first." && exit 1)
	@echo "Build tools: OK"

# Check PCSC dependencies for program_uicc_pcsc
check-pcsc-deps:
	@test -f /usr/include/PCSC/ifdhandler.h || (echo "Error: PCSC headers not found. Run 'make install-deps' first." && exit 1)
	@test -f /usr/lib/pcsc/drivers/ifd-ccid.bundle/Contents/Linux/libccid.so || (echo "Error: libccid not found. Run 'make install-deps' first." && exit 1)
	@echo "PCSC dependencies: OK"

# Install all dependencies
install-deps:
	@echo "Installing dependencies..."
	@bash install_dependencies.sh

program_uicc: program_uicc.c uicc.h milenage.h
	g++ --std=c++11 -g3 -I. -Wall program_uicc.c -o program_uicc
	@echo "Built: program_uicc (for serial card readers)"

program_uicc_pcsc: check-pcsc-deps program_uicc.c uicc.h milenage.h
	g++ --std=c++11 -g3 -DPCSC -I. -I/usr/include/PCSC  -Wall program_uicc.c  -L/usr/lib/pcsc/drivers/ifd-ccid.bundle/Contents/Linux -Wl,-rpath,/usr/lib/pcsc/drivers/ifd-ccid.bundle/Contents/Linux -lccid -lpcsclite -o program_uicc_pcsc
	@echo "Built: program_uicc_pcsc (for USB PC/SC card readers)"
	@echo "Note: Run 'sudo systemctl stop pcscd.socket pcscd.service' before using"

clean:
	rm -f program_uicc program_uicc_pcsc
	@echo "Cleaned build artifacts"

# Docker targets
.PHONY: docker-build docker-up docker-down docker-restart docker-logs docker-clean

docker-build:
	@echo "Building Docker images..."
	docker compose build
	@echo "Docker images built successfully!"

docker-up: program_uicc_pcsc
	@echo "Starting Docker containers..."
	docker compose up -d
	@echo ""
	@echo "=========================================="
	@echo "Services are starting..."
	@echo "=========================================="
	@echo "Frontend: http://localhost:8501"
	@echo "Backend API: http://localhost:9000"
	@echo "API Docs: http://localhost:9000/docs"
	@echo ""
	@echo "Check status: make docker-status"
	@echo "View logs: make docker-logs"
	@echo "=========================================="

docker-down:
	@echo "Stopping Docker containers..."
	docker compose down
	@echo "Containers stopped"

docker-restart:
	@echo "Restarting Docker containers..."
	docker compose restart
	@echo "Containers restarted"

docker-logs:
	docker compose logs -f

docker-status:
	@echo "Container Status:"
	@docker compose ps
	@echo ""
	@echo "Health Check:"
	@curl -s http://localhost:9000/health 2>/dev/null | python3 -m json.tool || echo "Backend not responding"

docker-clean:
	@echo "Cleaning Docker resources..."
	docker compose down -v
	docker image prune -f
	@echo "Docker cleanup complete"

docker-shell-backend:
	docker compose exec backend bash

docker-shell-frontend:
	docker compose exec frontend bash

# Debian Package Targets
deb:
	@echo "Building standard .deb package..."
	./build-deb.sh

deb-protected:
	@echo "Building protected .deb package..."
	./build-deb-protected.sh

deb-install:
	@if [ -f uicc-card-programmer_3.3.0_amd64.deb ]; then \
		echo "Installing package..."; \
		sudo dpkg -i uicc-card-programmer_3.3.0_amd64.deb; \
		echo "Installing dependencies..."; \
		sudo apt-get install -f; \
	else \
		echo "ERROR: Package not found. Run 'make deb' or 'make deb-protected' first."; \
		exit 1; \
	fi

deb-clean:
	@echo "Cleaning Debian package build artifacts..."
	rm -rf build/
	rm -f uicc-card-programmer_*.deb
	rm -f uicc-card-programmer_*.deb.md5
	rm -f uicc-card-programmer_*.deb.sha256
	@echo "Debian package cleanup complete"