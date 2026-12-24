# Generates ios/Brasa.xcodeproj with two apps: the one on the TV and the one on
# the phone. Runs on Linux (gem install xcodeproj), so the project can be
# changed without a Mac: edit here, run, commit the result.
require 'xcodeproj'
root = File.expand_path('../ios', __dir__)
path = File.join(root, 'Brasa.xcodeproj')
project = Xcodeproj::Project.new(path)

# Listed by name and not read from disk: the films are too large for git, and
# the project has to come out the same with and without them.
FILMS = %w[jul nyar jubel].flat_map { |f| ["#{f}-4k.mp4", "#{f}-1080.mp4", "#{f}.spar"] }

shared = project.main_group.new_group('Shared', 'Shared')
SHARED = Dir.children(File.join(root, 'Shared')).sort.reject { |n| n.start_with?('.') }.to_h { |n| [n, shared.new_reference(n)] }

def add(target, name, ref)
  if name.end_with?('.swift', '.metal')
    target.source_build_phase.add_file_reference(ref)
  else
    target.resources_build_phase.add_file_reference(ref)
  end
end

def app(project, root, name, folder, platform, version)
  target = project.new_target(:application, name, platform, version, nil, :swift)
  group = project.main_group.new_group(folder, folder)
  Dir.children(File.join(root, folder)).sort.each do |n|
    next if n.start_with?('.') || n.end_with?('.mp4')
    ref = group.new_reference(n)
    add(target, n, ref) unless n == 'Info.plist'
  end
  SHARED.each { |n, ref| add(target, n, ref) }
  target
end

# Every Apple TV from 2015 on can run tvOS 16 or later. iOS 15 is as far as the
# iPhone 6s and 7 go.
tv = app(project, root, 'Brasa', 'Brasa', :tvos, '16.0')
phone = app(project, root, 'BrasaTelefon', 'Telefon', :ios, '15.0')
films = project.main_group.new_group('Film', 'Film')
FILMS.each { |n| add(tv, n, films.new_reference(n)) }

common = {
  # The same identifier for both: in App Store Connect they are one app with two
  # platforms, and one invitation covers both.
  'PRODUCT_BUNDLE_IDENTIFIER' => 'se.agiletransition.brasa',
  'PRODUCT_NAME' => 'Brasa',
  'GENERATE_INFOPLIST_FILE' => 'NO',
  'MARKETING_VERSION' => '1.1.0',
  'CURRENT_PROJECT_VERSION' => '1',
  'SWIFT_VERSION' => '5.0',
  'DEVELOPMENT_TEAM' => '9R6F4TGQF5',
  'CODE_SIGN_STYLE' => 'Automatic',
  'ENABLE_PREVIEWS' => 'NO'
}
tv.build_configurations.each do |c|
  c.build_settings.merge!(common).merge!(
    'SDKROOT' => 'appletvos',
    'SUPPORTED_PLATFORMS' => 'appletvos appletvsimulator',
    'TARGETED_DEVICE_FAMILY' => '3',
    'INFOPLIST_FILE' => 'Brasa/Info.plist',
    'ASSETCATALOG_COMPILER_APPICON_NAME' => 'App Icon & Top Shelf Image'
  )
end
phone.build_configurations.each do |c|
  c.build_settings.merge!(common).merge!(
    'SDKROOT' => 'iphoneos',
    'SUPPORTED_PLATFORMS' => 'iphoneos iphonesimulator',
    'SUPPORTS_MACCATALYST' => 'NO',
    'TARGETED_DEVICE_FAMILY' => '1',
    'INFOPLIST_FILE' => 'Telefon/Info.plist',
    'ASSETCATALOG_COMPILER_APPICON_NAME' => 'AppIcon'
  )
end
# EAS writes the provisioning profile into this attribute and crashes with
# "Cannot read properties of undefined" when it is not there.
project.root_object.attributes['TargetAttributes'] =
  [tv, phone].to_h { |t| [t.uuid, { 'ProvisioningStyle' => 'Automatic' }] }
project.save

{ 'Brasa' => tv, 'BrasaTelefon' => phone }.each do |name, target|
  scheme = Xcodeproj::XCScheme.new
  scheme.add_build_target(target)
  scheme.set_launch_target(target)
  scheme.save_as(path, name, true)
end
