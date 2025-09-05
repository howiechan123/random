#include "bits.h"
#include "cache.h"

int get_set(Cache *cache, address_type address) {
  // TODO:
  //  Extract the set bits from a 32-bit address.
  //
int blockOff = cache -> block_bits;
address = address >> blockOff;
int setOff = cache -> set_bits;
setOff = 32 - setOff;
address = address << setOff;
address = address >> setOff;

  return address;
}

int get_line(Cache *cache, address_type address) {
  // TODO:
  // Extract the tag bits from a 32-bit address.
  //
int offset = cache -> set_bits + cache -> block_bits;
address = address >> offset;

  return address;
}

int get_byte(Cache *cache, address_type address) {
  // TODO
  // Extract the block offset (byte index) bits from a 32-bit address.
  //
int offset = cache -> block_bits;
offset = 32 - offset;
address = address << offset;
address = address >> offset;

  return address;
}
