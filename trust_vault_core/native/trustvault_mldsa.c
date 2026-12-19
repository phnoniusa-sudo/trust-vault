#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include <stdio.h>
#include <openssl/evp.h>
#include <openssl/core_names.h>
#include <openssl/err.h>

static EVP_PKEY *derive_mldsa_keypair(const char *alg_name, const uint8_t *seed32) {
    EVP_PKEY *pkey = NULL;
    EVP_PKEY_CTX *ctx = EVP_PKEY_CTX_new_from_name(NULL, alg_name, NULL);
    if (!ctx) return NULL;

    OSSL_PARAM params[2];
    params[0] = OSSL_PARAM_construct_octet_string(
        OSSL_PKEY_PARAM_ML_DSA_SEED, (void *)seed32, 32
    );
    params[1] = OSSL_PARAM_construct_end();

    if (EVP_PKEY_fromdata_init(ctx) == 1) {
        if (EVP_PKEY_fromdata(ctx, &pkey, EVP_PKEY_KEYPAIR, params) != 1) {
            pkey = NULL;
        }
    }
    EVP_PKEY_CTX_free(ctx);
    return pkey;
}

static EVP_PKEY *load_mldsa_public_key(const char *alg_name, const uint8_t *pk, size_t pk_len) {
    EVP_PKEY *pkey = NULL;
    EVP_PKEY_CTX *ctx = EVP_PKEY_CTX_new_from_name(NULL, alg_name, NULL);
    if (!ctx) return NULL;

    OSSL_PARAM params[2];
    params[0] = OSSL_PARAM_construct_octet_string(
        OSSL_PKEY_PARAM_PUB_KEY, (void *)pk, pk_len
    );
    params[1] = OSSL_PARAM_construct_end();

    if (EVP_PKEY_fromdata_init(ctx) == 1) {
        if (EVP_PKEY_fromdata(ctx, &pkey, EVP_PKEY_PUBLIC_KEY, params) != 1) {
            pkey = NULL;
        }
    }
    EVP_PKEY_CTX_free(ctx);
    return pkey;
}

int tv_mldsa_public_key_from_seed(
    const char *alg_name,
    const uint8_t *seed32,
    uint8_t *pk_out,
    size_t *pk_len_inout
) {
    if (!alg_name || !seed32 || !pk_out || !pk_len_inout) return -1;
    EVP_PKEY *pkey = derive_mldsa_keypair(alg_name, seed32);
    if (!pkey) return -2;

    size_t req_len = *pk_len_inout;
    int ok = EVP_PKEY_get_octet_string_param(pkey, OSSL_PKEY_PARAM_PUB_KEY, pk_out, req_len, &req_len);
    EVP_PKEY_free(pkey);
    if (ok != 1) return -3;

    *pk_len_inout = req_len;
    return 0;
}

int tv_mldsa_sign(
    const char *alg_name,
    const uint8_t *seed32,
    const uint8_t *msg,
    size_t msg_len,
    uint8_t *sig_out,
    size_t *sig_len_inout
) {
    if (!alg_name || !seed32 || !msg || !sig_out || !sig_len_inout) return -1;
    EVP_PKEY *pkey = derive_mldsa_keypair(alg_name, seed32);
    if (!pkey) return -2;

    EVP_SIGNATURE *sig_alg = EVP_SIGNATURE_fetch(NULL, alg_name, NULL);
    EVP_PKEY_CTX *sctx = EVP_PKEY_CTX_new_from_pkey(NULL, pkey, NULL);
    if (!sig_alg || !sctx) {
        if (sig_alg) EVP_SIGNATURE_free(sig_alg);
        if (sctx) EVP_PKEY_CTX_free(sctx);
        EVP_PKEY_free(pkey);
        return -3;
    }

    int rc = -4;
    if (EVP_PKEY_sign_message_init(sctx, sig_alg, NULL) == 1) {
        size_t sig_len = *sig_len_inout;
        if (EVP_PKEY_sign(sctx, sig_out, &sig_len, msg, msg_len) == 1) {
            *sig_len_inout = sig_len;
            rc = 0;
        }
    }

    EVP_PKEY_CTX_free(sctx);
    EVP_SIGNATURE_free(sig_alg);
    EVP_PKEY_free(pkey);
    return rc;
}

int tv_mldsa_verify(
    const char *alg_name,
    const uint8_t *pk,
    size_t pk_len,
    const uint8_t *msg,
    size_t msg_len,
    const uint8_t *sig,
    size_t sig_len
) {
    if (!alg_name || !pk || !msg || !sig) return -1;
    EVP_PKEY *pkey = load_mldsa_public_key(alg_name, pk, pk_len);
    if (!pkey) return -2;

    EVP_SIGNATURE *sig_alg = EVP_SIGNATURE_fetch(NULL, alg_name, NULL);
    EVP_PKEY_CTX *vctx = EVP_PKEY_CTX_new_from_pkey(NULL, pkey, NULL);
    if (!sig_alg || !vctx) {
        if (sig_alg) EVP_SIGNATURE_free(sig_alg);
        if (vctx) EVP_PKEY_CTX_free(vctx);
        EVP_PKEY_free(pkey);
        return -3;
    }

    int rc = -4;
    if (EVP_PKEY_verify_message_init(vctx, sig_alg, NULL) == 1) {
        int v = EVP_PKEY_verify(vctx, sig, sig_len, msg, msg_len);
        rc = (v == 1) ? 1 : 0;
    }

    EVP_PKEY_CTX_free(vctx);
    EVP_SIGNATURE_free(sig_alg);
    EVP_PKEY_free(pkey);
    return rc;
}
