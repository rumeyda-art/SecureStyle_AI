/*
 * SecureStyle AI - AES-256 Encryption Module
 * Implementation of AES-256 encryption/decryption functions
 * Provides end-to-end encryption for on-device data security
 */

#include "aes256.h"
#include <string.h>
#include <stdlib.h>
#include <time.h>

// AES S-box (Substitution box)
const uint8_t s_box[256] = {
    0x63, 0x7c, 0x77, 0x7b, 0xf2, 0x6b, 0x6f, 0xc5, 0x30, 0x01, 0x67, 0x2b, 0xfe, 0xd7, 0xab, 0x76,
    0xca, 0x82, 0xc9, 0x7d, 0xfa, 0x59, 0x47, 0xf0, 0xad, 0xd4, 0xa2, 0xaf, 0x9c, 0xa4, 0x72, 0xc0,
    0xb7, 0xfd, 0x93, 0x26, 0x36, 0x3f, 0xf7, 0xcc, 0x34, 0xa5, 0xe5, 0xf1, 0x71, 0xd8, 0x31, 0x15,
    0x04, 0xc7, 0x23, 0xc3, 0x18, 0x96, 0x05, 0x9a, 0x07, 0x12, 0x80, 0xe2, 0xeb, 0x27, 0xb2, 0x75,
    0x09, 0x83, 0x2c, 0x1a, 0x1b, 0x6e, 0x5a, 0xa0, 0x52, 0x3b, 0xd6, 0xb3, 0x29, 0xe3, 0x2f, 0x84,
    0x53, 0xd1, 0x00, 0xed, 0x20, 0xfc, 0xb1, 0x5b, 0x6a, 0xcb, 0xbe, 0x39, 0x4a, 0x4c, 0x58, 0xcf,
    0xd0, 0xef, 0xaa, 0xfb, 0x43, 0x4d, 0x33, 0x85, 0x45, 0xf9, 0x02, 0x7f, 0x50, 0x3c, 0x9f, 0xa8,
    0x51, 0xa3, 0x40, 0x8f, 0x92, 0x9d, 0x38, 0xf5, 0xbc, 0xb6, 0xda, 0x21, 0x10, 0xff, 0xf3, 0xd2,
    0xcd, 0x0c, 0x13, 0xec, 0x5f, 0x97, 0x44, 0x17, 0xc4, 0xa7, 0x7e, 0x3d, 0x64, 0x5d, 0x19, 0x73,
    0x60, 0x81, 0x4f, 0xdc, 0x22, 0x2a, 0x90, 0x88, 0x46, 0xee, 0xb8, 0x14, 0xde, 0x5e, 0x0b, 0xdb,
    0xe0, 0x32, 0x3a, 0x0a, 0x49, 0x06, 0x24, 0x5c, 0xc2, 0xd3, 0xac, 0x62, 0x91, 0x95, 0xe4, 0x79,
    0xe7, 0xc8, 0x37, 0x6d, 0x8d, 0xd5, 0x4e, 0xa9, 0x6c, 0x56, 0xf4, 0xea, 0x65, 0x7a, 0xae, 0x08,
    0xba, 0x78, 0x25, 0x2e, 0x1c, 0xa6, 0xb4, 0xc6, 0xe8, 0xdd, 0x74, 0x1f, 0x4b, 0xbd, 0x8b, 0x8a,
    0x70, 0x3e, 0xb5, 0x66, 0x48, 0x03, 0xf6, 0x0e, 0x61, 0x35, 0x57, 0xb9, 0x86, 0xc1, 0x1d, 0x9e,
    0xe1, 0xf8, 0x98, 0x11, 0x69, 0xd9, 0x8e, 0x94, 0x9b, 0x1e, 0x87, 0xe9, 0xce, 0x55, 0x28, 0xdf,
    0x8c, 0xa1, 0x89, 0x0d, 0xbf, 0xe6, 0x42, 0x68, 0x41, 0x99, 0x2d, 0x0f, 0xb0, 0x54, 0xbb, 0x16
};

// AES Inverse S-box
const uint8_t inv_s_box[256] = {
    0x52, 0x09, 0x6a, 0xd5, 0x30, 0x36, 0xa5, 0x38, 0xbf, 0x40, 0xa3, 0x9e, 0x81, 0xf3, 0xd7, 0xfb,
    0x7c, 0xe3, 0x39, 0x82, 0x9b, 0x2f, 0xff, 0x87, 0x34, 0x8e, 0x43, 0x44, 0xc4, 0xde, 0xe9, 0xcb,
    0x54, 0x7b, 0x94, 0x32, 0xa6, 0xc2, 0x23, 0x3d, 0xee, 0x4c, 0x95, 0x0b, 0x42, 0xfa, 0xc3, 0x4e,
    0x08, 0x2e, 0xa1, 0x66, 0x28, 0xd9, 0x24, 0xb2, 0x76, 0x5b, 0xa2, 0x49, 0x6d, 0x8b, 0xd1, 0x25,
    0x72, 0xf8, 0xf6, 0x64, 0x86, 0x68, 0x98, 0x16, 0xd4, 0xa4, 0x5c, 0xcc, 0x5d, 0x65, 0xb6, 0x92,
    0x6c, 0x70, 0x48, 0x50, 0xfd, 0xed, 0xb9, 0xda, 0x5e, 0x15, 0x46, 0x57, 0xa7, 0x8d, 0x9d, 0x84,
    0x90, 0xd8, 0xab, 0x00, 0x8c, 0xbc, 0xd3, 0x0a, 0xf7, 0xe4, 0x58, 0x05, 0xb8, 0xb3, 0x45, 0x06,
    0xd0, 0x2c, 0x1e, 0x8f, 0xca, 0x3f, 0x0f, 0x02, 0xc1, 0xaf, 0xbd, 0x03, 0x01, 0x13, 0x8a, 0x6b,
    0x3a, 0x91, 0x11, 0x41, 0x4f, 0x67, 0xdc, 0xea, 0x97, 0xf2, 0xcf, 0xce, 0xf0, 0xb4, 0xe6, 0x73,
    0x96, 0xac, 0x74, 0x22, 0xe7, 0xad, 0x35, 0x85, 0xe2, 0xf9, 0x37, 0xe8, 0x1c, 0x75, 0xdf, 0x6e,
    0x47, 0xf1, 0x1a, 0x71, 0x1d, 0x29, 0xc5, 0x89, 0x6f, 0xb7, 0x62, 0x0e, 0xaa, 0x18, 0xbe, 0x1b,
    0xfc, 0x56, 0x3e, 0x4b, 0xc6, 0xd2, 0x79, 0x20, 0x9a, 0xdb, 0xc0, 0xfe, 0x78, 0xcd, 0x5a, 0xf4,
    0x1f, 0xdd, 0xa8, 0x33, 0x88, 0x07, 0xc7, 0x31, 0xb1, 0x12, 0x10, 0x59, 0x27, 0x80, 0xec, 0x5f,
    0x60, 0x51, 0x7f, 0xa9, 0x19, 0xb5, 0x4a, 0x0d, 0x2d, 0xe5, 0x7a, 0x9f, 0x93, 0xc9, 0x9c, 0xef,
    0xa0, 0xe0, 0x3b, 0x4d, 0xae, 0x2a, 0xf5, 0xb0, 0xc8, 0xeb, 0xbb, 0x3c, 0x83, 0x53, 0x99, 0x61,
    0x17, 0x2b, 0x04, 0x7e, 0xba, 0x77, 0xd6, 0x26, 0xe1, 0x69, 0x14, 0x63, 0x55, 0x21, 0x0c, 0x7d
};

// Round constants for Key Expansion
const uint8_t rcon[11] = {
    0x00, 0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80, 0x1b, 0x36
};

// Helper function: RotWord
static uint32_t rot_word(uint32_t word) {
    return (word << 8) | (word >> 24);
}

// Helper function: SubWord
static uint32_t sub_word(uint32_t word) {
    return (s_box[(word >> 24) & 0xFF] << 24) |
           (s_box[(word >> 16) & 0xFF] << 16) |
           (s_box[(word >> 8) & 0xFF] << 8) |
           (s_box[word & 0xFF]);
}

// Key Expansion
static void key_expansion(aes_context_t *ctx) {
    uint32_t *key_words = (uint32_t *)ctx->key;
    uint32_t temp;
    int i = 0;
    
    // Copy the first 8 words (256-bit key)
    for (; i < 8; i++) {
        ctx->round_keys[i] = key_words[i];
    }
    
    // Generate the remaining words
    for (; i < 60; i++) {
        temp = ctx->round_keys[i - 1];
        
        if (i % 8 == 0) {
            temp = sub_word(rot_word(temp)) ^ (rcon[i / 8] << 24);
        } else if (i % 8 == 4) {
            temp = sub_word(temp);
        }
        
        ctx->round_keys[i] = ctx->round_keys[i - 8] ^ temp;
    }
}

// Initialize AES context
aes_error_t aes_init(aes_context_t *ctx, const uint8_t *key) {
    if (!ctx || !key) {
        return AES_ERROR_INVALID_KEY;
    }
    
    // Copy the key
    memcpy(ctx->key, key, AES_KEY_SIZE);
    
    // Expand the key
    key_expansion(ctx);
    
    return AES_SUCCESS;
}

// SubBytes transformation
static void sub_bytes(uint8_t *state) {
    for (int i = 0; i < 16; i++) {
        state[i] = s_box[state[i]];
    }
}

// InvSubBytes transformation
static void inv_sub_bytes(uint8_t *state) {
    for (int i = 0; i < 16; i++) {
        state[i] = inv_s_box[state[i]];
    }
}

// ShiftRows transformation
static void shift_rows(uint8_t *state) {
    uint8_t temp;
    
    // Row 1: shift left by 1
    temp = state[1];
    state[1] = state[5];
    state[5] = state[9];
    state[9] = state[13];
    state[13] = temp;
    
    // Row 2: shift left by 2
    temp = state[2];
    state[2] = state[10];
    state[10] = temp;
    temp = state[6];
    state[6] = state[14];
    state[14] = temp;
    
    // Row 3: shift left by 3
    temp = state[3];
    state[3] = state[15];
    state[15] = state[11];
    state[11] = state[7];
    state[7] = temp;
}

// InvShiftRows transformation
static void inv_shift_rows(uint8_t *state) {
    uint8_t temp;
    
    // Row 1: shift right by 1
    temp = state[13];
    state[13] = state[9];
    state[9] = state[5];
    state[5] = state[1];
    state[1] = temp;
    
    // Row 2: shift right by 2
    temp = state[2];
    state[2] = state[10];
    state[10] = temp;
    temp = state[6];
    state[6] = state[14];
    state[14] = temp;
    
    // Row 3: shift right by 3
    temp = state[3];
    state[3] = state[7];
    state[7] = state[11];
    state[11] = state[15];
    state[15] = temp;
}

// MixColumns transformation
static void mix_columns(uint8_t *state) {
    uint8_t temp[16];
    memcpy(temp, state, 16);
    
    for (int c = 0; c < 4; c++) {
        state[c*4]     = (uint8_t)(0x02 * temp[c*4] ^ 0x03 * temp[c*4+1] ^ temp[c*4+2] ^ temp[c*4+3]);
        state[c*4 + 1] = (uint8_t)(temp[c*4] ^ 0x02 * temp[c*4+1] ^ 0x03 * temp[c*4+2] ^ temp[c*4+3]);
        state[c*4 + 2] = (uint8_t)(temp[c*4] ^ temp[c*4+1] ^ 0x02 * temp[c*4+2] ^ 0x03 * temp[c*4+3]);
        state[c*4 + 3] = (uint8_t)(0x03 * temp[c*4] ^ temp[c*4+1] ^ temp[c*4+2] ^ 0x02 * temp[c*4+3]);
    }
}

// InvMixColumns transformation
static void inv_mix_columns(uint8_t *state) {
    uint8_t temp[16];
    memcpy(temp, state, 16);
    
    for (int c = 0; c < 4; c++) {
        state[c*4]     = (uint8_t)(0x0e * temp[c*4] ^ 0x0b * temp[c*4+1] ^ 0x0d * temp[c*4+2] ^ 0x09 * temp[c*4+3]);
        state[c*4 + 1] = (uint8_t)(0x09 * temp[c*4] ^ 0x0e * temp[c*4+1] ^ 0x0b * temp[c*4+2] ^ 0x0d * temp[c*4+3]);
        state[c*4 + 2] = (uint8_t)(0x0d * temp[c*4] ^ 0x09 * temp[c*4+1] ^ 0x0e * temp[c*4+2] ^ 0x0b * temp[c*4+3]);
        state[c*4 + 3] = (uint8_t)(0x0b * temp[c*4] ^ 0x0d * temp[c*4+1] ^ 0x09 * temp[c*4+2] ^ 0x0e * temp[c*4+3]);
    }
}

// AddRoundKey transformation
static void add_round_key(uint8_t *state, const uint32_t *round_key) {
    uint32_t *state_words = (uint32_t *)state;
    
    for (int i = 0; i < 4; i++) {
        state_words[i] ^= round_key[i];
    }
}

// Encrypt a single block
static void encrypt_block(aes_context_t *ctx, uint8_t *state) {
    // Initial round key addition
    add_round_key(state, ctx->round_keys);
    
    // Main rounds
    for (int round = 1; round < AES_ROUNDS; round++) {
        sub_bytes(state);
        shift_rows(state);
        mix_columns(state);
        add_round_key(state, ctx->round_keys + round * 4);
    }
    
    // Final round (no MixColumns)
    sub_bytes(state);
    shift_rows(state);
    add_round_key(state, ctx->round_keys + AES_ROUNDS * 4);
}

// Decrypt a single block
static void decrypt_block(aes_context_t *ctx, uint8_t *state) {
    // Initial round key addition
    add_round_key(state, ctx->round_keys + AES_ROUNDS * 4);
    
    // Main rounds
    for (int round = AES_ROUNDS - 1; round > 0; round--) {
        inv_shift_rows(state);
        inv_sub_bytes(state);
        add_round_key(state, ctx->round_keys + round * 4);
        inv_mix_columns(state);
    }
    
    // Final round (no InvMixColumns)
    inv_shift_rows(state);
    inv_sub_bytes(state);
    add_round_key(state, ctx->round_keys);
}

// ECB encryption
aes_error_t aes_encrypt_ecb(aes_context_t *ctx, const uint8_t *plaintext, 
                           uint8_t *ciphertext, size_t data_size) {
    if (!ctx || !plaintext || !ciphertext) {
        return AES_ERROR_INVALID_DATA;
    }
    
    if (data_size % AES_BLOCK_SIZE != 0) {
        return AES_ERROR_BUFFER_TOO_SMALL;
    }
    
    size_t num_blocks = data_size / AES_BLOCK_SIZE;
    
    for (size_t i = 0; i < num_blocks; i++) {
        uint8_t state[AES_BLOCK_SIZE];
        memcpy(state, plaintext + i * AES_BLOCK_SIZE, AES_BLOCK_SIZE);
        
        encrypt_block(ctx, state);
        
        memcpy(ciphertext + i * AES_BLOCK_SIZE, state, AES_BLOCK_SIZE);
    }
    
    return AES_SUCCESS;
}

// ECB decryption
aes_error_t aes_decrypt_ecb(aes_context_t *ctx, const uint8_t *ciphertext, 
                           uint8_t *plaintext, size_t data_size) {
    if (!ctx || !ciphertext || !plaintext) {
        return AES_ERROR_INVALID_DATA;
    }
    
    if (data_size % AES_BLOCK_SIZE != 0) {
        return AES_ERROR_BUFFER_TOO_SMALL;
    }
    
    size_t num_blocks = data_size / AES_BLOCK_SIZE;
    
    for (size_t i = 0; i < num_blocks; i++) {
        uint8_t state[AES_BLOCK_SIZE];
        memcpy(state, ciphertext + i * AES_BLOCK_SIZE, AES_BLOCK_SIZE);
        
        decrypt_block(ctx, state);
        
        memcpy(plaintext + i * AES_BLOCK_SIZE, state, AES_BLOCK_SIZE);
    }
    
    return AES_SUCCESS;
}

// CBC encryption
aes_error_t aes_encrypt_cbc(aes_context_t *ctx, const uint8_t *plaintext, 
                           uint8_t *ciphertext, size_t data_size, 
                           const uint8_t *iv) {
    if (!ctx || !plaintext || !ciphertext || !iv) {
        return AES_ERROR_INVALID_DATA;
    }
    
    if (data_size % AES_BLOCK_SIZE != 0) {
        return AES_ERROR_BUFFER_TOO_SMALL;
    }
    
    uint8_t prev_block[AES_BLOCK_SIZE];
    memcpy(prev_block, iv, AES_BLOCK_SIZE);
    
    size_t num_blocks = data_size / AES_BLOCK_SIZE;
    
    for (size_t i = 0; i < num_blocks; i++) {
        uint8_t state[AES_BLOCK_SIZE];
        
        // XOR with previous ciphertext block (or IV for first block)
        for (int j = 0; j < AES_BLOCK_SIZE; j++) {
            state[j] = plaintext[i * AES_BLOCK_SIZE + j] ^ prev_block[j];
        }
        
        encrypt_block(ctx, state);
        
        memcpy(ciphertext + i * AES_BLOCK_SIZE, state, AES_BLOCK_SIZE);
        memcpy(prev_block, state, AES_BLOCK_SIZE);
    }
    
    return AES_SUCCESS;
}

// CBC decryption
aes_error_t aes_decrypt_cbc(aes_context_t *ctx, const uint8_t *ciphertext, 
                           uint8_t *plaintext, size_t data_size, 
                           const uint8_t *iv) {
    if (!ctx || !ciphertext || !plaintext || !iv) {
        return AES_ERROR_INVALID_DATA;
    }
    
    if (data_size % AES_BLOCK_SIZE != 0) {
        return AES_ERROR_BUFFER_TOO_SMALL;
    }
    
    uint8_t prev_block[AES_BLOCK_SIZE];
    memcpy(prev_block, iv, AES_BLOCK_SIZE);
    
    size_t num_blocks = data_size / AES_BLOCK_SIZE;
    
    for (size_t i = 0; i < num_blocks; i++) {
        uint8_t state[AES_BLOCK_SIZE];
        uint8_t current_block[AES_BLOCK_SIZE];
        
        memcpy(current_block, ciphertext + i * AES_BLOCK_SIZE, AES_BLOCK_SIZE);
        memcpy(state, current_block, AES_BLOCK_SIZE);
        
        decrypt_block(ctx, state);
        
        // XOR with previous ciphertext block (or IV for first block)
        for (int j = 0; j < AES_BLOCK_SIZE; j++) {
            plaintext[i * AES_BLOCK_SIZE + j] = state[j] ^ prev_block[j];
        }
        
        memcpy(prev_block, current_block, AES_BLOCK_SIZE);
    }
    
    return AES_SUCCESS;
}

// Generate random key
void aes_generate_key(uint8_t *key) {
    if (!key) return;
    
    srand(time(NULL));
    for (int i = 0; i < AES_KEY_SIZE; i++) {
        key[i] = (uint8_t)(rand() % 256);
    }
}

// Generate random IV
void aes_generate_iv(uint8_t *iv) {
    if (!iv) return;
    
    srand(time(NULL));
    for (int i = 0; i < AES_BLOCK_SIZE; i++) {
        iv[i] = (uint8_t)(rand() % 256);
    }
}

// PKCS#7 padding
aes_error_t aes_pad_data(uint8_t *data, size_t *data_size, size_t block_size) {
    if (!data || !data_size) {
        return AES_ERROR_INVALID_DATA;
    }
    
    uint8_t padding_value = block_size - (*data_size % block_size);
    
    if (*data_size + padding_value > MAX_DATA_SIZE) {
        return AES_ERROR_BUFFER_TOO_SMALL;
    }
    
    for (int i = 0; i < padding_value; i++) {
        data[*data_size + i] = padding_value;
    }
    
    *data_size += padding_value;
    return AES_SUCCESS;
}

// Remove PKCS#7 padding
aes_error_t aes_unpad_data(uint8_t *data, size_t *data_size, size_t block_size) {
    if (!data || !data_size || *data_size == 0) {
        return AES_ERROR_INVALID_DATA;
    }
    
    uint8_t padding_value = data[*data_size - 1];
    
    if (padding_value == 0 || padding_value > block_size) {
        return AES_ERROR_INVALID_DATA;
    }
    
    // Verify padding
    for (int i = 1; i <= padding_value; i++) {
        if (data[*data_size - i] != padding_value) {
            return AES_ERROR_INVALID_DATA;
        }
    }
    
    *data_size -= padding_value;
    return AES_SUCCESS;
}

// Secure memory zero
void secure_zero_memory(void *ptr, size_t size) {
    if (!ptr || size == 0) return;
    
    volatile uint8_t *p = (volatile uint8_t *)ptr;
    for (size_t i = 0; i < size; i++) {
        p[i] = 0;
    }
}

// Secure memory compare (timing attack resistant)
int secure_compare(const uint8_t *a, const uint8_t *b, size_t size) {
    if (!a || !b) return -1;
    
    volatile uint8_t result = 0;
    
    for (size_t i = 0; i < size; i++) {
        result |= a[i] ^ b[i];
    }
    
    return result == 0;
}

// High-level encryption function
aes_error_t secure_encrypt_user_data(const uint8_t *plaintext, size_t plaintext_size,
                                    uint8_t **ciphertext, size_t *ciphertext_size,
                                    const uint8_t *user_key) {
    if (!plaintext || !ciphertext || !ciphertext_size || !user_key) {
        return AES_ERROR_INVALID_DATA;
    }
    
    aes_context_t ctx;
    uint8_t iv[AES_BLOCK_SIZE];
    size_t padded_size = plaintext_size;
    uint8_t *padded_data = NULL;
    
    // Initialize context
    aes_error_t result = aes_init(&ctx, user_key);
    if (result != AES_SUCCESS) {
        return result;
    }
    
    // Generate IV
    aes_generate_iv(iv);
    
    // Allocate memory for padded data
    padded_data = malloc(MAX_DATA_SIZE);
    if (!padded_data) {
        return AES_ERROR_BUFFER_TOO_SMALL;
    }
    
    // Copy and pad data
    memcpy(padded_data, plaintext, plaintext_size);
    result = aes_pad_data(padded_data, &padded_size, AES_BLOCK_SIZE);
    if (result != AES_SUCCESS) {
        free(padded_data);
        return result;
    }
    
    // Allocate memory for ciphertext (IV + encrypted data)
    *ciphertext_size = AES_BLOCK_SIZE + padded_size;
    *ciphertext = malloc(*ciphertext_size);
    if (!*ciphertext) {
        free(padded_data);
        return AES_ERROR_BUFFER_TOO_SMALL;
    }
    
    // Copy IV to beginning of ciphertext
    memcpy(*ciphertext, iv, AES_BLOCK_SIZE);
    
    // Encrypt data
    result = aes_encrypt_cbc(&ctx, padded_data, *ciphertext + AES_BLOCK_SIZE, 
                            padded_size, iv);
    
    // Clean up
    secure_zero_memory(padded_data, MAX_DATA_SIZE);
    secure_zero_memory(&ctx, sizeof(ctx));
    free(padded_data);
    
    if (result != AES_SUCCESS) {
        free(*ciphertext);
        *ciphertext = NULL;
        *ciphertext_size = 0;
    }
    
    return result;
}

// High-level decryption function
aes_error_t secure_decrypt_user_data(const uint8_t *ciphertext, size_t ciphertext_size,
                                    uint8_t **plaintext, size_t *plaintext_size,
                                    const uint8_t *user_key) {
    if (!ciphertext || !plaintext || !plaintext_size || !user_key) {
        return AES_ERROR_INVALID_DATA;
    }
    
    if (ciphertext_size < AES_BLOCK_SIZE) {
        return AES_ERROR_BUFFER_TOO_SMALL;
    }
    
    aes_context_t ctx;
    uint8_t iv[AES_BLOCK_SIZE];
    size_t encrypted_size = ciphertext_size - AES_BLOCK_SIZE;
    
    // Initialize context
    aes_error_t result = aes_init(&ctx, user_key);
    if (result != AES_SUCCESS) {
        return result;
    }
    
    // Extract IV
    memcpy(iv, ciphertext, AES_BLOCK_SIZE);
    
    // Allocate memory for decrypted data
    uint8_t *decrypted_data = malloc(MAX_DATA_SIZE);
    if (!decrypted_data) {
        return AES_ERROR_BUFFER_TOO_SMALL;
    }
    
    // Decrypt data
    result = aes_decrypt_cbc(&ctx, ciphertext + AES_BLOCK_SIZE, decrypted_data, 
                            encrypted_size, iv);
    
    if (result != AES_SUCCESS) {
        secure_zero_memory(&ctx, sizeof(ctx));
        free(decrypted_data);
        return result;
    }
    
    // Remove padding
    size_t unpadded_size = encrypted_size;
    result = aes_unpad_data(decrypted_data, &unpadded_size, AES_BLOCK_SIZE);
    
    if (result != AES_SUCCESS) {
        secure_zero_memory(&ctx, sizeof(ctx));
        secure_zero_memory(decrypted_data, MAX_DATA_SIZE);
        free(decrypted_data);
        return result;
    }
    
    // Allocate memory for plaintext
    *plaintext = malloc(unpadded_size);
    if (!*plaintext) {
        secure_zero_memory(&ctx, sizeof(ctx));
        secure_zero_memory(decrypted_data, MAX_DATA_SIZE);
        free(decrypted_data);
        return AES_ERROR_BUFFER_TOO_SMALL;
    }
    
    // Copy decrypted data
    memcpy(*plaintext, decrypted_data, unpadded_size);
    *plaintext_size = unpadded_size;
    
    // Clean up
    secure_zero_memory(&ctx, sizeof(ctx));
    secure_zero_memory(decrypted_data, MAX_DATA_SIZE);
    free(decrypted_data);
    
    return AES_SUCCESS;
}
