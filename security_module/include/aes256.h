/*
 * SecureStyle AI - AES-256 Encryption Module
 * Header file for AES-256 encryption/decryption functions
 * Provides end-to-end encryption for on-device data security
 */

#ifndef AES256_H
#define AES256_H

#include <stdint.h>
#include <stddef.h>

// AES-256 constants
#define AES_KEY_SIZE 32           // 256 bits = 32 bytes
#define AES_BLOCK_SIZE 16         // 128 bits = 16 bytes
#define AES_ROUNDS 14             // Number of rounds for AES-256

// Maximum data size for encryption (can be adjusted)
#define MAX_DATA_SIZE 4096

// Structure to hold AES context
typedef struct {
    uint32_t round_keys[60];      // Expanded key schedule (14 rounds * 4 words + 4)
    uint8_t key[AES_KEY_SIZE];    // 256-bit encryption key
} aes_context_t;

// Error codes
typedef enum {
    AES_SUCCESS = 0,
    AES_ERROR_INVALID_KEY = -1,
    AES_ERROR_INVALID_DATA = -2,
    AES_ERROR_BUFFER_TOO_SMALL = -3,
    AES_ERROR_INVALID_CONTEXT = -4,
    AES_ERROR_ENCRYPTION_FAILED = -5,
    AES_ERROR_DECRYPTION_FAILED = -6
} aes_error_t;

// S-box and inverse S-box for SubBytes step
extern const uint8_t s_box[256];
extern const uint8_t inv_s_box[256];

// Round constants for Key Expansion
extern const uint8_t rcon[11];

// Core AES functions
aes_error_t aes_init(aes_context_t *ctx, const uint8_t *key);
aes_error_t aes_encrypt_ecb(aes_context_t *ctx, const uint8_t *plaintext, 
                           uint8_t *ciphertext, size_t data_size);
aes_error_t aes_decrypt_ecb(aes_context_t *ctx, const uint8_t *ciphertext, 
                           uint8_t *plaintext, size_t data_size);
aes_error_t aes_encrypt_cbc(aes_context_t *ctx, const uint8_t *plaintext, 
                           uint8_t *ciphertext, size_t data_size, 
                           const uint8_t *iv);
aes_error_t aes_decrypt_cbc(aes_context_t *ctx, const uint8_t *ciphertext, 
                           uint8_t *plaintext, size_t data_size, 
                           const uint8_t *iv);

// Utility functions
void aes_generate_key(uint8_t *key);
void aes_generate_iv(uint8_t *iv);
aes_error_t aes_pad_data(uint8_t *data, size_t *data_size, size_t block_size);
aes_error_t aes_unpad_data(uint8_t *data, size_t *data_size, size_t block_size);

// Security utilities
void secure_zero_memory(void *ptr, size_t size);
int secure_compare(const uint8_t *a, const uint8_t *b, size_t size);

// High-level secure data wrapper functions
aes_error_t secure_encrypt_user_data(const uint8_t *plaintext, size_t plaintext_size,
                                    uint8_t **ciphertext, size_t *ciphertext_size,
                                    const uint8_t *user_key);
aes_error_t secure_decrypt_user_data(const uint8_t *ciphertext, size_t ciphertext_size,
                                    uint8_t **plaintext, size_t *plaintext_size,
                                    const uint8_t *user_key);

#endif // AES256_H
