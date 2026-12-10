set -eu
for stage in ST08-B ST08-C ST09 ST10 ST-Omega; do
 sha256sum -c "SHA256-PUTM-$stage.txt"
done
for verifier in verify_putm_st08_00.py verify_putm_st08a.py verify_putm_st08b.py verify_putm_st08c.py verify_putm_st09.py verify_putm_st10.py verify_putm_omega.py; do
 python3 -B "$verifier"
done
