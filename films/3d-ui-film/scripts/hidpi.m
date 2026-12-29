// The test build believes the screen has SCALE pixels to a point, so its shots are sharp enough for close-ups. Only for your own unhardened builds.
#import <AppKit/AppKit.h>
#import <objc/runtime.h>
static CGFloat k(id s, SEL c) { return atof(getenv("SCALE") ?: "2"); }
__attribute__((constructor)) static void go(void) { for (Class c in @[NSScreen.class, NSWindow.class]) method_setImplementation(class_getInstanceMethod(c, @selector(backingScaleFactor)), (IMP)k); }
