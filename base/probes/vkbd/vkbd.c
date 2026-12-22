/* vkbd <evdev keycode> <hold ms>: press a key through the virtual
   keyboard protocol, hold it, release it. */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/mman.h>
#include <time.h>
#include <wayland-client.h>
#include <xkbcommon/xkbcommon.h>
#include "vk.h"

static struct wl_seat *seat;
static struct zwp_virtual_keyboard_manager_v1 *manager;

static void global(void *d, struct wl_registry *r, uint32_t name,
                   const char *iface, uint32_t version) {
    if (!strcmp(iface, wl_seat_interface.name))
        seat = wl_registry_bind(r, name, &wl_seat_interface, 1);
    else if (!strcmp(iface, zwp_virtual_keyboard_manager_v1_interface.name))
        manager = wl_registry_bind(r, name,
            &zwp_virtual_keyboard_manager_v1_interface, 1);
}
static void global_remove(void *d, struct wl_registry *r, uint32_t n) {}
static const struct wl_registry_listener listener = {global, global_remove};

static uint32_t now(void) {
    struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1000 + t.tv_nsec / 1000000;
}

int main(int argc, char **argv) {
    int key = atoi(argv[1]), hold = atoi(argv[2]);
    struct wl_display *display = wl_display_connect(NULL);
    if (!display) { fprintf(stderr, "no display\n"); return 1; }
    struct wl_registry *registry = wl_display_get_registry(display);
    wl_registry_add_listener(registry, &listener, NULL);
    wl_display_roundtrip(display);
    if (!seat || !manager) { fprintf(stderr, "no seat or manager\n"); return 1; }
    struct zwp_virtual_keyboard_v1 *kb =
        zwp_virtual_keyboard_manager_v1_create_virtual_keyboard(manager, seat);
    struct xkb_context *ctx = xkb_context_new(0);
    struct xkb_rule_names names = {0};
    struct xkb_keymap *map = xkb_keymap_new_from_names(ctx, &names, 0);
    char *text = xkb_keymap_get_as_string(map, XKB_KEYMAP_FORMAT_TEXT_V1);
    size_t size = strlen(text) + 1;
    int fd = memfd_create("keymap", 0);
    write(fd, text, size);
    zwp_virtual_keyboard_v1_keymap(kb, WL_KEYBOARD_KEYMAP_FORMAT_XKB_V1, fd, size);
    wl_display_roundtrip(display);
    usleep(200000);
    zwp_virtual_keyboard_v1_key(kb, now(), key, WL_KEYBOARD_KEY_STATE_PRESSED);
    wl_display_roundtrip(display);
    usleep(hold * 1000);
    zwp_virtual_keyboard_v1_key(kb, now(), key, WL_KEYBOARD_KEY_STATE_RELEASED);
    wl_display_roundtrip(display);
    return 0;
}
