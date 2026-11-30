CROSS   ?= arm-none-eabi-
CC      := $(CROSS)gcc
CFLAGS  := -mcpu=cortex-m4 -mthumb -mfloat-abi=soft -O2 -g -std=gnu11 \
           -ffreestanding -fno-tree-loop-distribute-patterns \
           -Wall -Wextra -Werror
LDFLAGS := -T k64f.ld -nostdlib -Wl,--build-id=none,-Map,build/imu_crudo.map

all: build/imu_crudo.bin

build/imu_crudo.elf: main.c startup.c trama.h k64f.ld | build
	$(CC) $(CFLAGS) $(LDFLAGS) startup.c main.c -lgcc -o $@

build/imu_crudo.bin: build/imu_crudo.elf verificar_imagen.py
	$(CROSS)objcopy -O binary --gap-fill 0xFF $< $@.tmp
	python3 verificar_imagen.py $@.tmp
	mv $@.tmp $@

build:
	mkdir -p build

clean:
	rm -rf build

.PHONY: all clean
